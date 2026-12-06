"""Fluid motion primitives (Apple-design pass).

A spring is interruptible and velocity-aware: retargeting starts from the
current on-screen value and velocity, so a reversal never hits a brick
wall. When the OS asks for reduced motion, every animation degrades to
the final state immediately.

The preference probes are lazy and cached: they only run when an
animation is actually requested (and never at import).
"""

from __future__ import annotations

import math
import os
import subprocess
import sys

from PySide6.QtCore import QElapsedTimer, QObject, QTimer

_PREFS: dict[str, bool] = {}


def _macos_boolean(key: str) -> bool | None:
    """Read a boolean from macOS Accessibility preferences, if available."""
    if not sys.platform == "darwin":
        return None
    try:
        out = subprocess.run(
            ["defaults", "read", "com.apple.universalaccess", key],
            capture_output=True, text=True, timeout=1.5, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    raw = out.stdout.strip().lower()
    if raw in ("1", "true", "yes"):
        return True
    if raw in ("0", "false", "no"):
        return False
    return None


def _pref(env_name: str, mac_key: str, default: bool = False) -> bool:
    raw = os.environ.get(env_name)
    if raw is not None:
        return raw.strip().lower() not in ("", "0", "false", "off", "no")
    if mac_key in _PREFS:
        return _PREFS[mac_key]
    value = _macos_boolean(mac_key)
    _PREFS[mac_key] = default if value is None else value
    return _PREFS[mac_key]


def reduced_motion() -> bool:
    return _pref("VIRTDECK_REDUCE_MOTION", "reduceMotion")


def reduced_transparency() -> bool:
    return _pref("VIRTDECK_REDUCE_TRANSPARENCY", "reduceTransparency")


def spring_step(value: float, velocity: float, target: float,
                response: float, damping: float, dt: float) -> tuple[float, float]:
    """One Euler step of a damped spring. Pure and unit-testable.

    ``response`` is the time scale in seconds (smaller = snappier),
    ``damping`` 1.0 is critically damped, <1.0 overshoots.
    """
    dt = max(0.0, min(float(dt), 0.05))
    omega = 2.0 * math.pi / max(float(response), 0.05)
    accel = (-omega * omega * (value - target)
             - 2.0 * damping * omega * velocity)
    velocity += accel * dt
    value += velocity * dt
    if abs(value - target) < 1e-3 and abs(velocity) < 1e-2:
        return target, 0.0
    return value, velocity


class Spring(QObject):
    """Drive a scalar from its live value with an interruptible spring."""

    def __init__(self, on_value, response: float = 0.35,
                 damping: float = 1.0, parent=None):
        super().__init__(parent)
        self._on_value = on_value
        self._response = response
        self._damping = damping
        self._value: float | None = None
        self._target: float | None = None
        self._velocity = 0.0
        self._last_ms = 0
        self._clock = QElapsedTimer()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

    @property
    def value(self):
        return self._value

    def stop(self) -> None:
        self._timer.stop()

    def jump(self, value: float) -> None:
        """Set the value now (used for reduced motion and initial state)."""
        self._timer.stop()
        self._value = self._target = float(value)
        self._velocity = 0.0
        self._emit()

    def to(self, target: float, velocity: float = 0.0,
           immediate: bool = False) -> None:
        """Retarget from the current value; velocity is carried through."""
        target = float(target)
        if immediate or reduced_motion() or self._value is None:
            self.jump(target)
            return
        self._target = target
        self._velocity = float(velocity)
        if not self._timer.isActive():
            self._clock.start()
            self._last_ms = 0
            self._timer.start()

    def _tick(self) -> None:
        elapsed = self._clock.elapsed()
        dt = (elapsed - self._last_ms) / 1000.0
        self._last_ms = elapsed
        self._value, self._velocity = spring_step(
            self._value, self._velocity, self._target,
            self._response, self._damping, dt)
        self._emit()
        if self._value == self._target and self._velocity == 0.0:
            self._timer.stop()

    def _emit(self) -> None:
        try:
            self._on_value(self._value)
        except RuntimeError:
            self._timer.stop()   # the widget is gone


def fade_in_window(widget, response: float = 0.28, start: float = 0.0):
    """Fade a top-level widget in with a spring; returns the driver."""
    spring = Spring(widget.setWindowOpacity, response=response)
    if reduced_motion():
        widget.setWindowOpacity(1.0)
        spring.jump(1.0)
        return spring
    widget.setWindowOpacity(start)
    spring.jump(start)
    spring.to(1.0)
    return spring
