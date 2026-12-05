import argparse
import logging
import os
import sys
import traceback

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s",
    force=True
)


def _excepthook(exc_type, exc_value, tb):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, tb)
        return
    logger.error(
        "Unhandled exception: %s: %s\n%s",
        exc_type.__name__,
        exc_value,
        "".join(traceback.format_exception(exc_type, exc_value, tb)),
    )


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="virtdeck",
        description="Desktop client for Proxmox VE and Proxmox Backup Server",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="build the main window headless (offscreen), no network, then exit",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="print the version and exit",
    )
    return parser.parse_args(argv)


def _run_smoke():
    """Headless construction check used by CI (no event loop, no network).

    MainWindow(smoke=True) builds the full widget tree but skips its initial
    refresh and does not start its timers, so no socket is opened.
    """
    # Choose the platform before QApplication construction; the env var wins
    # when the caller already set one (CI sets it explicitly too).
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

    from PySide6.QtWidgets import QApplication

    from .config import load_config, load_ui_state
    from .ui.theme import install_base_icon_style

    app = QApplication.instance() or QApplication([sys.argv[0]])
    install_base_icon_style()

    from .ui.i18n import set_language

    set_language(load_ui_state("language") or "en")

    from .ui.mainwindow import MainWindow

    window = MainWindow(load_config(), smoke=True)
    window.show()
    # Deliberately no app.exec(): smoke verifies construction, not idling.
    app.processEvents()
    window.close()
    return 0


def main(argv=None):
    args = _parse_args(argv)
    if args.version:
        from . import __version__

        print(__version__)
        return 0
    if args.smoke:
        return _run_smoke()

    from PySide6.QtWidgets import QApplication

    sys.excepthook = _excepthook
    app = QApplication(sys.argv)

    # PM_SmallIconSize = base_size() before widgets are created: otherwise
    # all places without setIconSize (detail panel, tabs) draw 16px icons
    from .ui.theme import install_base_icon_style
    install_base_icon_style()

    from .config import load_config, load_ui_state
    from .ui.i18n import set_language
    lang = load_ui_state("language") or "en"
    set_language(lang)

    nodes_cfg = load_config()

    from .ui.mainwindow import MainWindow
    window = MainWindow(nodes_cfg)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
