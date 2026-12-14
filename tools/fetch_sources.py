#!/usr/bin/env python3
"""Acquire pinned source bytes for local analysis; never execute downloaded Lua."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def source_entries(manifest, include_context=False):
    context = {
        "ReplicatedStorage/CardLibrary.lua", "ReplicatedStorage/Packs.lua",
        "ReplicatedStorage/FloorMode/FloorDecks.lua", "ReplicatedStorage/AutoCost.lua",
        "ReplicatedStorage/CardStats.lua", "ReplicatedStorage/Quest/AllQuests.lua",
        "ReplicatedStorage/Effects.lua", "ReplicatedStorage/EffectsService.lua",
        "ReplicatedStorage/Battle.lua", "ReplicatedStorage/NewPatchNotes.lua",
        "ServerScriptService/Handlers/Battlehandlers.lua",
        "ServerScriptService/Handlers/Deckhandlers.lua",
        "ServerScriptService/Modules/DeckUtil.lua",
    }
    for entry in manifest["tree"]:
        path = entry["path"]
        if entry["type"] != "blob":
            continue
        if re.fullmatch(r"ReplicatedStorage/CardLibrary/[^/]+(?:/Settings)?\.lua", path) or (include_context and path in context):
            yield entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "sources/manifests/i0mu-tree.json")
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache/i0mu")
    parser.add_argument("--include-context", action="store_true", help="Also download pinned mechanics/deck/pack reference files")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    commit = manifest["commit"]
    repository = manifest["repository"]
    if not re.fullmatch(r"[a-f0-9]{40}", commit) or not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        raise ValueError("Manifest must contain a pinned commit and a GitHub owner/repository")
    verified = downloaded = 0
    failures = []
    for entry in source_entries(manifest, args.include_context):
        relative = PurePosixPath(entry["path"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Unsafe source path")
        destination = args.cache / relative
        if destination.exists() and git_blob_sha(destination.read_bytes()) == entry["sha"]:
            verified += 1
            continue
        url = "https://raw.githubusercontent.com/" + repository + "/" + commit + "/" + urllib.parse.quote(str(relative), safe="/")
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "BloxCardsMemory/0.1"})
            with urllib.request.urlopen(request, timeout=30) as response:
                data = response.read(8_000_001)
            if len(data) > 8_000_000 or git_blob_sha(data) != entry["sha"]:
                raise ValueError("Source size or Git blob SHA does not match pinned manifest")
            data.decode("utf-8")
            destination.parent.mkdir(parents=True, exist_ok=True)
            temp = destination.with_suffix(destination.suffix + ".download")
            temp.write_bytes(data)
            temp.replace(destination)
            verified += 1
            downloaded += 1
        except Exception as exc:
            failures.append({"path": str(relative), "error": str(exc)})
    print(json.dumps({"commit": commit, "verified": verified, "downloaded": downloaded, "failures": failures}, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
