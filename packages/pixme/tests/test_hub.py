"""pixme hub on the full example: the files are there, the page's data matches sprite.json, nothing owner-specific."""

import json
import re
from pathlib import Path

from pixme.cli import main
from pixme.hub import PAGE

FULL = Path(__file__).parents[3] / "examples" / "full"
OWNER = ("henil", "files_token", "../f/")  # the owner's name and domain, the old token and its path


def test_hub_full(tmp_path):
    out = tmp_path / "hub"
    assert main(["hub", "--dir", str(FULL), "--out", str(out), "--title", "Full"]) == 0
    m = json.loads((FULL / "sprite.json").read_text())["actions"]
    for p in (
        "index.html",
        "export/wall-atlas.png",
        "export/wall-atlas.json",
        "vendor/gifenc.esm.js",
        "vendor/gif-worker.js",
        "vendor/gifenc-LICENSE.txt",
        "icons/favicon-32.png",
        "icons/icon-180.png",
        "icons/manifest.webmanifest",
        "files/index.json",
        "files/README.txt",
    ):
        assert (out / p).is_file(), p
    for n in m:
        assert (out / "export" / n / f"{n}-1x.gif").is_file()
        for s in (".gif", "-anim.png", "-emoji.gif", "-sheet.zip", "-frames.zip"):
            assert (out / "files" / f"{n}{s}").is_file(), n + s

    page = (out / "index.html").read_text()
    block = re.search(r"// DATA:BEGIN.*?\n(const PX.*?)\nconst DATA = \[(.*?)// DATA:END", page, re.S)
    assert block.group(1) == 'const PX = 61, BIG = 976, FILES_DIR = "files";'
    rows = json.loads("[" + block.group(2) + "]")
    assert {r[0] for r in rows} == set(m)
    for n, made, ms, loop in rows:
        assert ms == sum(t for _, t in m[n]["frames"]) and loop == int(m[n]["loop"])
        assert re.fullmatch(r"\d{4}-\d\d-\d\d", made)
    assert "<title>Full</title>" in page and "{{" not in page

    index = json.loads((out / "files" / "index.json").read_text())
    assert list(index) == [r[0] for r in rows]
    for n, made, ms, loop in rows:
        assert index[n] == {
            "gif": f"{n}.gif",
            "apng": f"{n}-anim.png",
            "emoji": f"{n}-emoji.gif",
            "sheet": f"{n}-sheet.zip",
            "frames": f"{n}-frames.zip",
            "made": made,
            "ms": ms,
            "loop": bool(loop),
        }
    atlas = json.loads((out / "export" / "wall-atlas.json").read_text())
    assert {n: a["d"] for n, a in atlas.items()} == {n: [t for _, t in a["frames"]] for n, a in m.items()}

    template = (PAGE / "index.html").read_text().lower()
    for text in (page.lower(), template):
        assert [s for s in OWNER if s in text] == []
    assert "celebrate" not in template  # no action name built in
    assert "henil" not in (out / "files" / "README.txt").read_text().lower()


def test_hub_secret_path_is_kept_and_dates_stay(tmp_path):
    out = tmp_path / "hub"
    assert main(["hub", "--dir", str(FULL), "--out", str(out), "--secret"]) == 0
    (token,) = [p.name for p in (out / "files").iterdir()]
    index = out / "files" / token / "index.json"
    data = json.loads(index.read_text())
    data["idle"]["made"] = "2020-01-02"  # an earlier build's date is kept, not re-read from the frames
    index.write_text(json.dumps(data))
    (out / "keep.txt").write_text("not ours")
    assert main(["hub", "--dir", str(FULL), "--out", str(out), "--secret"]) == 0
    assert [p.name for p in (out / "files").iterdir()] == [token]
    assert f'FILES_DIR = "files/{token}"' in (out / "index.html").read_text()
    assert json.loads(index.read_text())["idle"]["made"] == "2020-01-02"
    assert (out / "keep.txt").exists()
