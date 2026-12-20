"""Mandatory unified Qt C++ bridge regression tests."""

from __future__ import annotations

from pathlib import Path

import pytest

pytestmark = [
    pytest.mark.shadow,
    pytest.mark.cpp,
    pytest.mark.qt,
]


@pytest.fixture(scope="session")
def qt_app():
    from PySide6.QtWidgets import QApplication

    return QApplication.instance() or QApplication(["darkelf-bridge-tests"])


def test_window_configuration(qt_app):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shadow.native_qt import configure_window

    window = QMainWindow()
    try:
        window.setWindowTitle("Before configuration")

        assert configure_window(window) is True
        assert window.minimumWidth() == 650
        assert window.minimumHeight() == 440
        assert window.width() == 1200
        assert window.height() == 800
        assert window.windowTitle() == ""
        assert window.windowFlags() & Qt.FramelessWindowHint
    finally:
        window.close()


def test_toolbar_configuration(qt_app):
    from PySide6.QtCore import QSize
    from PySide6.QtWidgets import QToolBar
    from shadow.native_qt import configure_toolbar

    toolbar = QToolBar()
    try:
        toolbar.setMovable(True)
        toolbar.setIconSize(QSize(16, 16))

        assert configure_toolbar(toolbar) is True
        assert not toolbar.isMovable()
        assert toolbar.iconSize().width() == 24
        assert toolbar.iconSize().height() == 24
    finally:
        toolbar.close()


def test_native_window_bridge(qt_app):
    from darkelf_qt import library_path
    from PySide6.QtCore import qVersion
    from shadow import native_qt

    bridge = native_qt._bridge()
    library = Path(bridge._name)

    assert library.is_file()
    assert library.name == Path(library_path()).name
    assert bridge is native_qt._bridge()
    assert bridge.darkelf_qt_build_version().decode() == qVersion()

    assert callable(bridge.darkelf_qt_window_configure)
    assert callable(bridge.darkelf_qt_toolbar_configure)


def test_native_toolbar_bridge(qt_app, capsys):
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QToolBar, QToolButton
    from shadow.native_qt import configure_toolbar_buttons

    toolbar = QToolBar()

    try:
        actions = [QAction(name, toolbar) for name in ("Back", "Forward", "Reload")]

        for action in actions:
            toolbar.addAction(action)

        bookmark = QToolButton()
        toolbar.addWidget(bookmark)

        assert configure_toolbar_buttons(toolbar, bookmark, actions) is True

        assert not toolbar.isMovable()
        assert toolbar.iconSize().width() == 24
        assert toolbar.iconSize().height() == 24
        assert toolbar.property("darkelfPhase1Applied") is True

        buttons = [toolbar.widgetForAction(action) for action in actions]

        assert all(button.autoRaise() for button in buttons)

        styles = ["".join(button.styleSheet().split()) for button in [bookmark, *buttons]]

        assert len(set(styles)) == 1
        assert all("border-radius:10px" in style for style in styles)

        assert "Native C++ toolbar buttons styled" in capsys.readouterr().out

    finally:
        toolbar.close()


@pytest.mark.parametrize(
    "target",
    ["window", "toolbar"],
)
@pytest.mark.parametrize(
    "failure",
    ["native_error", "bridge_unavailable"],
)
def test_native_bridge_failure(qt_app, monkeypatch, target, failure):
    from PySide6.QtWidgets import QMainWindow, QToolBar
    from shadow import native_qt

    if target == "window":
        widget = QMainWindow()
        configure = native_qt.configure_window
    else:
        widget = QToolBar()
        configure = native_qt.configure_toolbar

    try:
        if failure == "native_error":
            monkeypatch.setattr(
                native_qt,
                "_fn",
                lambda *_args: lambda *_values: 0,
            )
            expected = f"Native {target} failed"
        else:

            def unavailable():
                raise RuntimeError("Native bridge unavailable")

            monkeypatch.setattr(
                native_qt,
                "_bridge",
                unavailable,
            )
            expected = "Native bridge unavailable"

        with pytest.raises(RuntimeError, match=expected):
            configure(widget)
    finally:
        widget.close()
