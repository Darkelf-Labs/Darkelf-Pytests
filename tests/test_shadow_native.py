"""Mandatory native backend integration tests."""

from __future__ import annotations

import hashlib
from importlib.metadata import requires, version

import pytest
from packaging.requirements import Requirement

pytestmark = [pytest.mark.shadow, pytest.mark.native]


@pytest.fixture
def native():
    return pytest.importorskip("darkelf_native")


def test_native_backend_contract(native):
    expected = version("darkelf-native")
    assert native.browser_backend_info() == (expected, 1, False)


def test_native_dependency_alignment(native):
    installed = version("darkelf-native")
    dependencies = requires("darkelf-shadow") or []

    matches = [
        Requirement(item) for item in dependencies if Requirement(item).name == "darkelf-native"
    ]

    assert len(matches) == 1
    assert str(matches[0].specifier) == f"=={installed}"
    assert native.browser_backend_info()[0] == installed


@pytest.mark.parametrize(
    "host,expected",
    [
        ("a.example.com", True),
        ("example.com", True),
        ("fakeexample.com", False),
        ("example.com.evil.net", False),
    ],
)
def test_native_domain_boundaries(native, host, expected):
    assert native.is_domain(host, "example.com") is expected


def test_native_tracking_query(native):
    assert (
        native.strip_tracking_query(
            "a=%26&utm_source=x&a=2&flag",
            ["utm_source"],
        )
        == "a=%26&a=2&flag"
    )


def test_native_crypto_reference(native):
    data = b"Darkelf native regression"
    assert native.pq_sha3_512(data) == hashlib.sha3_512(data).digest()


def test_native_script_shield(native):
    shield = native.NativeScriptShield("standard", [], ["blocked.test"])

    assert shield.allows_request("site.test", "blocked.test", "script")

    shield.set_mode("enhanced")

    assert not shield.allows_request("site.test", "blocked.test", "script")

    shield.set_mode("strict")
    assert not shield.allows_javascript("site.test")

    shield.set_permission("site.test", "temporary")
    assert shield.allows_javascript("site.test")


def test_native_sentinel(native):
    state = native.NativeSentinelState()
    state.tracker_hits = 2
    state.malware_hits = 1
    assert state.threat_score() == 8


def test_native_observation_accounting(native):
    session = native.NativePQSession()

    session.observe("chain", "fingerprint")
    session.observe("chain", "fingerprint")

    assert session.total_requests == 2
    assert session.observed() == 1

    session.clear()

    assert session.total_requests == 0
    assert session.observed() == 0


def test_native_cosmetic_rules(native):
    engine = native.CosmeticEngine("example.com##.advert")

    assert ".advert" in engine.css_for_host("news.example.com")
    assert ".advert" not in engine.css_for_host("unrelated.net")


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "http://127.0.0.1/",
        "http://169.254.169.254/",
        "http://localhost/",
    ],
)
def test_native_subscription_security(native, url):
    with pytest.raises(ValueError):
        native.download_filter_list(url, 1024)
