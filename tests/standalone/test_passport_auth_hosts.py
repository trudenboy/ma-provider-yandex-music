"""Regression tests for the ya-passport-auth host allow-list."""

from __future__ import annotations

from ya_passport_auth import ClientConfig


def test_regional_yandex_hosts_are_allowed() -> None:
    """Regional Yandex domains and their auth subtrees pass the default allow-list."""
    config = ClientConfig()
    for host in (
        "yandex.uz",
        "passport.yandex.uz",
        "sso.passport.yandex.kz",
        "yandex.by",
        "www.yandex.com.tr",
    ):
        assert config.is_host_allowed(host)
    assert not config.is_host_allowed("evilyandex.uz")
