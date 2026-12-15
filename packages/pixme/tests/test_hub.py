"""pixme hub on the full example: the files are there, the page's data matches sprite.json, nothing owner-specific."""

import json
import re
import shutil
from pathlib import Path

from pixme.cli import main
from pixme.hub import PAGE

FULL = Path(__file__).parents[3] / "examples" / "full"
OWNER = ("henil", "files_token", "../f/")  # the owner's name and domain, the old token and its path


def test_hub_full(tmp_path):
    out = tmp_path / "hub"
    before = (FULL / "hub-dates.json").read_text()
    assert main(["hub", "--dir", str(FULL), "--out", str(out), "--title", "Full"]) == 0
    assert (FULL / "hub-dates.json").read_text() == before  # every date known: the file is left as it was
    dates = json.loads(before)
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
    for n, made, ms, loop, notes in rows:
        assert ms == sum(t for _, t in m[n]["frames"]) and loop == int(m[n]["loop"])
        assert made == dates[n] and notes == m[n].get("notes", "")[:240]
    assert [r[1] for r in rows] == sorted((r[1] for r in rows), reverse=True)  # newest day first
    assert "<title>Full</title>" in page and "{{" not in page

    index = json.loads((out / "files" / "index.json").read_text())
    assert list(index) == [r[0] for r in rows]
    for n, made, ms, loop, _ in rows:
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


def small(tmp_path, keep) -> Path:
    """A copy of the full example with only the actions in ``keep``: a hub build of a few actions is enough here."""
    sprite = tmp_path / "sprite"
    shutil.copytree(FULL, sprite)
    for p in (sprite / "actions").glob("*.py"):
        if p.stem not in keep and not p.name.startswith("_"):
            p.unlink()
    m = json.loads((sprite / "sprite.json").read_text())
    m["actions"] = {n: a for n, a in m["actions"].items() if n in keep}
    (sprite / "sprite.json").write_text(json.dumps(m))
    return sprite


def test_hub_secret_path_is_kept_and_dates_stay(tmp_path):
    sprite = small(tmp_path, {"idle", "wake", "sleep"})
    out = sprite / "hub"
    assert main(["hub", "--dir", str(sprite), "--secret"]) == 0
    (token,) = [p.name for p in (out / "files").iterdir()]
    # A date missing from hub-dates.json comes back from the last build, not from the frame files' times.
    dates_file = sprite / "hub-dates.json"
    dates = json.loads(dates_file.read_text())
    index = out / "files" / token / "index.json"
    data = json.loads(index.read_text())
    data["idle"]["made"] = "2020-01-02"
    index.write_text(json.dumps(data))
    del dates["idle"]
    dates["wake"] = "2021-03-04"  # a hand edit wins
    dates_file.write_text(json.dumps(dates))
    (out / "keep.txt").write_text("not ours")
    assert main(["hub", "--dir", str(sprite), "--secret"]) == 0
    assert [p.name for p in (out / "files").iterdir()] == [token]
    assert f'FILES_DIR = "files/{token}"' in (out / "index.html").read_text()
    after = json.loads(dates_file.read_text())
    assert after["idle"] == "2020-01-02" and after["wake"] == "2021-03-04"
    assert json.loads(index.read_text())["wake"]["made"] == "2021-03-04"
    assert (out / "keep.txt").exists()


def test_hub_is_careful_with_notes_folders_and_names(tmp_path):
    sprite = small(tmp_path, {"alert", "idle"})
    m = json.loads((sprite / "sprite.json").read_text())
    m["actions"]["alert"]["notes"] = "hi </script><script>alert(1)</script>"
    (sprite / "sprite.json").write_text(json.dumps(m))
    assert main(["hub", "--dir", str(sprite)]) == 0
    page = (sprite / "hub" / "index.html").read_text()
    assert "<script>alert(1)" not in page and "\\u003c/script>" in page  # a note cannot end the page's script
    assert not (sprite / "hub" / ".pixme-hub-build").exists()
    other = tmp_path / "other"
    other.mkdir()
    (other / "notes.txt").write_text("mine")
    assert main(["hub", "--dir", str(sprite), "--out", str(other)]) == 1  # not a hub: left alone
    assert (other / "notes.txt").read_text() == "mine" and not (other / "files").exists()
    m["actions"]["alert-anim"] = m["actions"]["alert"]
    (sprite / "sprite.json").write_text(json.dumps(m))
    assert main(["hub", "--dir", str(sprite)]) == 1  # alert-anim.png would be both alert's APNG and alert-anim's GIF


def test_hub_secret_from_the_environment(tmp_path, monkeypatch):
    sprite = small(tmp_path, {"idle", "nod"})
    monkeypatch.setenv("PIXME_HUB_SECRET", "a-fixed_Secret9")
    assert main(["hub", "--dir", str(sprite), "--secret"]) == 0
    assert (sprite / "hub" / "files" / "a-fixed_Secret9" / "index.json").is_file()
    monkeypatch.setenv("PIXME_HUB_SECRET", "../oops")
    assert main(["hub", "--dir", str(sprite), "--secret"]) != 0  # not a safe path segment: refused
