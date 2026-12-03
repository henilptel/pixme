import json
import shutil
from pathlib import Path

import pytest

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def sprite(tmp_path):
    """make(actions={name: source}, **manifest_overrides) -> a sprite folder on the demo base (me-raised.png)."""

    def make(actions=None, **extra):
        shutil.copy(FIX / "me-raised.png", tmp_path / "base.png")
        m = {"version": 1, "size": [61, 61], "base": "base.png", "palette": "auto", "accents": [], "actions": {}, **extra}
        (tmp_path / "sprite.json").write_text(json.dumps(m))
        (tmp_path / "actions").mkdir(exist_ok=True)
        for name, src in (actions or {}).items():
            (tmp_path / "actions" / f"{name}.py").write_text(src)
        return tmp_path

    return make


@pytest.fixture
def blink_src():
    return (FIX / "actions" / "blink.py").read_text()
