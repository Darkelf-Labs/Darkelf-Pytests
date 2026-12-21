"""Installed native Rust command and wheel integration tests."""

import json
import os
import shutil
import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path

import pytest

pytestmark = [pytest.mark.native_cli, pytest.mark.rust, pytest.mark.integration]

CLI = "darkelf-cli"
OSINT = "darkelf-osint-lite"


def run_tool(name, tmp_path, *args, input_text="", timeout=30):
    """Execute the installed binary in an isolated working directory."""
    executable = shutil.which(name)
    assert executable is not None, f"Required native executable missing: {name}"
    path = Path(executable).resolve()
    assert path.is_relative_to(Path(sys.prefix).resolve()), (
        f"{name} is outside the test Python environment: {path}"
    )
    return subprocess.run(
        [str(path), *args],
        input=input_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=tmp_path,
        timeout=timeout,
        check=False,
    )


def successful(result):
    assert result.returncode == 0, result.stdout + "\n" + result.stderr
    return result.stdout


@pytest.mark.parametrize(("name", "version"), [(CLI, "2.0.0"), (OSINT, "4.0.0")])
def test_installed_native_version(tmp_path, name, version):
    assert distribution(name).version == version
    assert successful(run_tool(name, tmp_path, "--version")).strip() == f"{name} {version}"


@pytest.mark.parametrize("name", [CLI, OSINT])
def test_native_binary_format(name):
    executable = shutil.which(name)
    assert executable is not None
    with Path(executable).open("rb") as handle:
        magic = handle.read(4)
    assert (
        magic == b"\x7fELF"
        or magic[:2] == b"MZ"
        or magic
        in {
            b"\xcf\xfa\xed\xfe",
            b"\xfe\xed\xfa\xcf",
            b"\xca\xfe\xba\xbe",
            b"\xbe\xba\xfe\xca",
            b"\xca\xfe\xba\xbf",
        }
    ), f"Not a native executable: {executable}"


def test_cli_help_and_no_tor(tmp_path):
    output = successful(run_tool(CLI, tmp_path, "--help"))
    for flag in ("--browser", "--theme", "--preview-interface", "--check-search"):
        assert flag in output
    assert "--bundled-tor" not in output
    assert "--tor-port" not in output
    assert "--check-tor" not in output
    assert not any(file.name == "darkelf-bundle.json" for file in distribution(CLI).files or [])


def test_cli_menu_and_quit(tmp_path):
    output = successful(run_tool(CLI, tmp_path, input_text="q\n"))
    for label in ("Darkelf Main Menu", "[1] Browser", "[2] CLI Mode", "[Q] Quit"):
        assert label in output


def test_cli_command_mode(tmp_path):
    output = successful(run_tool(CLI, tmp_path, input_text="2\nhelp\nexit\nq\n"))
    for command in ("search <query>", "open <url>", "debug <query>", "stealth", "exit"):
        assert command in output
    assert "Exiting Darkelf" in output


@pytest.mark.parametrize("theme", ["dark", "hacker", "light", "blue"])
def test_cli_theme_arguments(tmp_path, theme):
    # The native Rust tests cover actual panel rendering and exact ANSI sequences.
    output = successful(run_tool(CLI, tmp_path, "--theme", theme, input_text="q\n"))
    assert "Darkelf Main Menu" in output


def test_cli_rejects_invalid_theme(tmp_path):
    result = run_tool(CLI, tmp_path, "--theme", "not-a-theme")
    assert result.returncode != 0
    assert "invalid value" in result.stderr.lower()


@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://127.0.0.1/"])
def test_cli_blocks_unsafe_urls(tmp_path, url):
    result = run_tool(CLI, tmp_path, input_text=f"2\nopen {url}\nexit\nq\n")
    successful(result)
    assert "Error:" in result.stderr
    assert "Only HTTP and HTTPS" in result.stderr or "Local IP blocked" in result.stderr


def test_osint_help(tmp_path):
    output = successful(run_tool(OSINT, tmp_path, "--help"))
    for flag in ("--no-banner", "--quiet", "--tor-port", "--bundled-tor", "--check-tor"):
        assert flag in output


@pytest.mark.parametrize("args", [("--tor-port", "0"), ("--bundled-tor", "--tor-port", "9050")])
def test_osint_rejects_invalid_tor_options(tmp_path, args):
    # Clap rejects these before starting Tor or making any network request.
    result = run_tool(OSINT, tmp_path, *args)
    assert result.returncode != 0
    assert "error:" in result.stderr.lower()


def test_osint_bundled_tor_files():
    root = (Path(sys.prefix) / "share" / OSINT / "tor").resolve()
    manifest_path = root / "darkelf-bundle.json"
    assert manifest_path.is_file(), f"Missing installed Tor manifest: {manifest_path}"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["bundle_version"] == "16.0.4"
    assert manifest["license_files"], "Tor license notices missing"

    filenames = [manifest[key] for key in ("tor", "geoip", "geoip6", "lyrebird")]
    filenames.extend(manifest["license_files"])
    for name in filenames:
        path = (root / name).resolve()
        assert path.is_relative_to(root), f"Invalid bundle path: {name}"
        assert path.is_file(), f"Missing bundled file: {name}"
        assert path.stat().st_size > 0, f"Empty bundled file: {name}"


live_only = pytest.mark.skipif(
    os.environ.get("DARKELF_LIVE_NETWORK") != "1",
    reason="Set DARKELF_LIVE_NETWORK=1 to explicitly run external network tests",
)


@pytest.mark.live_network
@live_only
def test_cli_live_search(tmp_path):
    output = successful(run_tool(CLI, tmp_path, "--check-search", timeout=180))
    assert "Verified search:" in output


@pytest.mark.live_network
@live_only
def test_osint_live_bundled_tor(tmp_path):
    output = successful(run_tool(OSINT, tmp_path, "--bundled-tor", "--check-tor", timeout=180))
    assert "Tor verified: Bundled Tor Expert" in output


@pytest.mark.live_network
@live_only
def test_osint_menu_and_indicator_export(tmp_path):
    output = successful(
        run_tool(
            OSINT,
            tmp_path,
            "--bundled-tor",
            "--no-banner",
            input_text="8\n3\ny\nindicators.json\nr\nq\ny\n",
            timeout=180,
        )
    )
    for label in (
        "1) scan",
        "2) dork",
        "3) indicators",
        "4) fetch",
        "5) whois/dns",
        "6) scribe",
        "7) viewer",
        "8) help",
        "q) quit",
        "Darkelf CLI Help",
        "Indicators Summary",
        "No previous search results.",
    ):
        assert label in output

    data = json.loads((tmp_path / "indicators.json").read_text(encoding="utf-8"))
    assert data["exported_at"]
    assert data["indicators"] == {
        key: [] for key in ("emails", "domains", "ips", "hashes", "usernames", "phones")
    }
