"""Tests pinning runtime packaging metadata against standalone audit invariants."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]


def test_ya_passport_auth_requirement_matches_and_omits_ma_extra() -> None:
    """
    `ya-passport-auth` pin must match between manifest and pyproject without `[ma]`.

    Music Assistant provides `music-assistant-models`, so requesting the `[ma]`
    extra on `ya-passport-auth` is redundant in runtime installs and pulls
    transitive `orjson` into standalone security audits.
    """
    manifest = json.loads((_REPO_ROOT / "provider/manifest.json").read_text(encoding="utf-8"))
    with (_REPO_ROOT / "pyproject.toml").open("rb") as fh:
        pyproject = tomllib.load(fh)

    manifest_ya = [r for r in manifest["requirements"] if r.startswith("ya-passport-auth")]
    pyproject_ya = [
        d for d in pyproject["project"]["dependencies"] if d.startswith("ya-passport-auth")
    ]

    assert len(manifest_ya) == 1
    assert manifest_ya == pyproject_ya
    assert manifest_ya[0].startswith("ya-passport-auth==")
    assert "[" not in manifest_ya[0]
