"""Apple-design motion gates: spring integration + preference fallbacks."""

from virtdeck.ui import motion


def test_spring_step_settles_on_target():
    value = velocity = 0.0
    for _ in range(300):
        value, velocity = motion.spring_step(
            value, velocity, 1.0, response=0.35, damping=1.0, dt=1 / 60)
    assert value == 1.0
    assert velocity == 0.0


def test_spring_retarget_keeps_momentum():
    """Interruption starts from the live value and carries velocity."""
    value = velocity = 0.0
    for _ in range(6):
        value, velocity = motion.spring_step(
            value, velocity, 1.0, response=0.35, damping=1.0, dt=1 / 60)
    assert value > 0.0 and velocity > 0.0
    next_value, _ = motion.spring_step(
        value, velocity, 0.0, response=0.35, damping=1.0, dt=1 / 60)
    # The spring has to decelerate: it does not teleport to the new target.
    assert next_value > 0.0
    assert next_value < 1.0


def test_low_damping_overshoots_but_converges():
    value = velocity = 0.0
    peak = 0.0
    for _ in range(400):
        value, velocity = motion.spring_step(
            value, velocity, 1.0, response=0.3, damping=0.7, dt=1 / 60)
        peak = max(peak, value)
    assert peak > 1.0
    assert value == 1.0


def test_reduced_motion_env_override(monkeypatch):
    monkeypatch.setenv("VIRTDECK_REDUCE_MOTION", "1")
    assert motion.reduced_motion() is True
    monkeypatch.setenv("VIRTDECK_REDUCE_MOTION", "0")
    assert motion.reduced_motion() is False


def test_reduced_transparency_env_override(monkeypatch):
    monkeypatch.setenv("VIRTDECK_REDUCE_TRANSPARENCY", "1")
    assert motion.reduced_transparency() is True
    monkeypatch.setenv("VIRTDECK_REDUCE_TRANSPARENCY", "false")
    assert motion.reduced_transparency() is False
