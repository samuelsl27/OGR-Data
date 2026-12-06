from __future__ import annotations

import sys


USAGE = "usage: ogr-data [--self-test REPORT.json]"


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv if argv is None else argv)
    # spec 043 RF-6: the check the executables pass before they are published
    if "--self-test" in argv:
        i = argv.index("--self-test")
        if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
            if sys.stderr is not None:
                print(f"{USAGE}\n--self-test needs the path of the JSON report", file=sys.stderr)
            return 2
        from .gui.selftest import self_test_main

        return self_test_main(argv[i + 1])

    from PySide6.QtWidgets import QApplication

    from .gui import i18n
    from .gui.app_icon import app_icon, set_windows_app_id
    from .gui.main_window import MainWindow
    from .gui.settings import app_settings

    set_windows_app_id()  # spec 036: before the first window, or the taskbar keeps Python's icon
    app = QApplication(sys.argv)
    app.setWindowIcon(app_icon())  # spec 036: every window and dialog inherits it
    # spec 024: interface language (saved choice; first start follows the system)
    language = i18n.saved_language(app_settings())
    i18n.set_language(language)
    i18n.install_qt_translator(app, language)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
