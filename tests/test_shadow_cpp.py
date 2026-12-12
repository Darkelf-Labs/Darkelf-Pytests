"""Qt C++ bridge integration and fallback regression tests."""

from __future__ import annotations

import os
import platform
from pathlib import Path

import pytest

pytestmark = [pytest.mark.shadow, pytest.mark.cpp, pytest.mark.qt]


@pytest.fixture
def qt_app():
    widgets = pytest.importorskip("PySide6.QtWidgets")
    return widgets.QApplication.instance() or widgets.QApplication(["darkelf-bridge-tests"])


def test_window_fallback(qt_app, monkeypatch):
    pytest.importorskip("shadow")

    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shadow.native_window import configure_window

    monkeypatch.setenv("DARKELF_DISABLE_QT_WINDOW_BRIDGE", "1")

    window = QMainWindow()
    try:
        assert configure_window(window) is False
        assert window.minimumWidth() == 650
        assert window.minimumHeight() == 440
        assert window.windowFlags() & Qt.FramelessWindowHint
    finally:
        window.close()


def test_toolbar_fallback(qt_app, monkeypatch):
    pytest.importorskip("shadow")

    from PySide6.QtWidgets import QToolBar
    from shadow.native_toolbar import configure_toolbar

    monkeypatch.setenv("DARKELF_DISABLE_QT_TOOLBAR_BRIDGE", "1")

    toolbar = QToolBar()
    try:
        configure_toolbar(toolbar)
        assert not toolbar.isMovable()
        assert toolbar.iconSize().width() == 24
        assert toolbar.iconSize().height() == 24
    finally:
        toolbar.close()


def test_native_window_bridge(qt_app, monkeypatch):
    if os.environ.get("DARKELF_REQUIRE_CPP") != "1":
        pytest.skip("Production C++ bridge test not requested")

    assert platform.system() == "Darwin"
    assert platform.machine() == "arm64"

    from PySide6.QtWidgets import QMainWindow
    from shadow import native_window

    monkeypatch.delenv("DARKELF_DISABLE_QT_WINDOW_BRIDGE", raising=False)

    library = Path(native_window.__file__).parent / "_native" / "libdarkelf_qt_window_bridge.dylib"

    assert library.is_file()

    window = QMainWindow()
    try:
        assert native_window.configure_window(window) is True
    finally:
        window.close()


def test_native_toolbar_bridge(qt_app, monkeypatch, capsys):
    if os.environ.get("DARKELF_REQUIRE_CPP") != "1":
        pytest.skip("Production C++ bridge test not requested")

    assert platform.system() == "Darwin"
    assert platform.machine() == "arm64"

    from PySide6.QtWidgets import QToolBar
    from shadow import native_toolbar

    monkeypatch.delenv("DARKELF_DISABLE_QT_TOOLBAR_BRIDGE", raising=False)

    library = (
        Path(native_toolbar.__file__).parent / "_native" / "libdarkelf_qt_toolbar_bridge.dylib"
    )

    assert library.is_file()

    toolbar = QToolBar()
    try:
        native_toolbar.configure_toolbar(toolbar)

        assert "Native C++ toolbar configured" in capsys.readouterr().out
        assert not toolbar.isMovable()
    finally:
        toolbar.close()
