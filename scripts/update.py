"""Build one metadata record per GitHub release channel."""
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/Fenix46/kstuff-ng-14.xx"
NAME = "ElKerninoStuff"
TAG = r"v?[0-9]+(?:\.[0-9]+)+(?:[-+][A-Za-z0-9.-]+)?"
TITLE = NAME + " for PS5"


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def record(channel, release_id, tag, published):
    reviewed = (release_id, tag) == (497183849, "v0.1.4")
    return dict(
        id="elkerninostuff-ps5" + ("" if channel == "stable" else "-prerelease"),
        icon_key="elkerninostuff-ps5", name=NAME, author="Fenix46 and contributors", source=SOURCE,
        category="Homebrew", version=tag, release_id=release_id, channel=channel,
        published_at=published, last_update=published[:10],
        description=("Upstream credits @eymenhuda with faster 14.xx FPKG installation."
                     if reviewed else "See upstream release notes."),
        details_url=f"{SOURCE}/releases/tag/{tag}",
        firmware={
            "developer_fpkg_profiles": "14.00 14.10 14.20 14.22 14.23 14.40 14.42".split() if reviewed else [],
            "developer_retail_test": "14.23, FPKG installation and one game launch" if reviewed else None,
            "independently_confirmed": [],
            "evidence": f"{SOURCE}/blob/{tag}/README.md#compatibility" if reviewed else None,
        },
    )


def validate(doc):
    schema = parse((ROOT / "payloads.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(doc)
    rows = doc["payloads"]
    for field in ("channel", "version", "release_id"):
        if len({r[field] for r in rows}) != len(rows):
            raise ValueError("duplicate " + field)
    for r in rows:
        if r != record(r["channel"], r["release_id"], r["version"], r["published_at"]):
            raise ValueError("inconsistent release metadata")


def update(pages, path=ROOT / "payloads.json"):
    if not isinstance(pages, list) or not pages:
        raise ValueError("expected paginated release list")
    selected = {}
    ids, tags = set(), set()
    for page in pages:
        if not isinstance(page, list) or not page:
            raise ValueError("empty or malformed release page")
        for item in page:
            if type(item["draft"]) is not bool or type(item["prerelease"]) is not bool:
                raise ValueError("invalid release flags")
            if item["draft"]:
                continue
            rid, tag, date = item["id"], item["tag_name"], item["published_at"]
            if type(rid) is not int or rid <= 0 or not re.fullmatch(TAG, tag):
                raise ValueError("invalid release identity")
            datetime.strptime(date, "%Y-%m-%dT%H:%M:%SZ")
            if len(date) != 20 or rid in ids or tag in tags:
                raise ValueError("invalid timestamp or duplicate release")
            ids.add(rid)
            tags.add(tag)
            channel = "prerelease" if item["prerelease"] else "stable"
            selected[channel] = max(selected.get(channel, ()), (date, rid, tag))
    if "stable" not in selected:
        raise ValueError("missing stable release")
    rows = [record(c, rid, tag, date) for c in ("stable", "prerelease")
            if c in selected for date, rid, tag in [selected[c]]]
    doc = dict(name=TITLE, icons_url="icons.json", payloads=rows)
    validate(doc)
    if path.exists():
        old = parse(path.read_bytes())
        validate(old)
        if rows[0]["published_at"] < old["payloads"][0]["published_at"]:
            raise ValueError("stable publication moved backwards")
        if old == doc:
            return False
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            tmp.write((json.dumps(doc, indent=2) + "\n").encode())
            tmp.close()
            temp.chmod(0o644)
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return True


if __name__ == "__main__":
    if sys.argv[1:] == ["--validate"]:
        validate(parse((ROOT / "payloads.json").read_bytes()))
    else:
        print("Updated" if update(parse(sys.stdin.read())) else "Unchanged")
