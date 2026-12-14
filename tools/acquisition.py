#!/usr/bin/env python3
"""Import, inspect and validate selected pinned quest/acquisition facts.

This deliberately imports factual fields only: no quest prose or upstream code.
Lua input is read as data and is never executed. Current rewards and NPC unlocks
must be verified independently of this unofficial historical snapshot.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote
import urllib.request

from catalogue import ROOT, load_cards, wiki_card_id
from fetch_sources import git_blob_sha
from lua_subset import Node, read_module, walk


SNAPSHOT = "database/acquisition/i0mu-66ae8cd-quests.json"
RECEIPT = "database/acquisition/import-report.json"
INDEX = "wiki/quests/source-quests.md"
SPECIAL = "ReplicatedStorage/Quest/AllSpecialQuests.lua"
GENERAL = "ReplicatedStorage/Quest/AllQuests.lua"
SELECTION = (
    (SPECIAL, None, "BEGINNER_TASKS", (
        "PurchaseCardPack", "EditDeck", "CheckQuests", "BeatAnAI",
        "PlayBattle", "ReachLevel3", "CompleteStarterQuests")),
    (GENERAL, "Story", "DUELIST_DEVIL", (
        "BotDuelists1", "BotDuelists2", "BotDuelists3")),
    (GENERAL, "Seasonals", "DEMON_WARS_FACTION_REWARDS", (
        "JoinDWFaction", "EarnDWCurrency1", "EarnDWCurrency2",
        "EarnDWCurrency3", "EarnDWCurrency4", "EarnDWCurrency5")),
)


def stable_id(repository, path, category, key):
    identity = json.dumps([repository, path, category, key], ensure_ascii=False,
                          separators=(",", ":"))
    return "quest-" + hashlib.sha256(identity.encode()).hexdigest()[:16]


def literal(node):
    """Translate only explicit literal data, keeping empty maps as maps."""
    if node is None:
        return None
    if node.kind == "literal":
        return node.value
    if node.kind != "table" or node.duplicates():
        raise ValueError("Unsupported expression or duplicate source fields")
    fields = node.effective_fields()
    if any(isinstance(field.key, Node) for field in node.fields()):
        raise ValueError("Computed source keys are unsupported")
    if fields and all(not field.explicit for field in fields):
        return [literal(field.value) for field in fields]
    return {str(field.key): literal(field.value) for field in fields}


def resolve_reward_cards(rewards, cards, repository, commit):
    cards = [card for card in cards if card.get("source", {}).get("repository") == repository
             and card.get("source", {}).get("commit") == commit]
    by_id = {card["id"]: card for card in cards}
    result = []
    for key, quantity in sorted(rewards.get("Cards", {}).items()):
        matches = [card for card in cards if card["source_key"] == key]
        item = {"source_key": key, "quantity": quantity,
                "resolution": "UNRESOLVED", "card_id": None,
                "definition_id": None, "variant_of": None,
                "wiki_card_id": None}
        if len(matches) == 1:
            card = matches[0]
            item.update(resolution="EXACT_SOURCE_KEY", card_id=card["id"],
                        definition_id=card["definition_id"],
                        variant_of=card.get("variant_of"),
                        wiki_card_id=wiki_card_id(card, by_id))
        elif len(matches) > 1:
            item["resolution"] = "AMBIGUOUS_SOURCE_KEY"
        result.append(item)
    return result


def make_record(node, *, key, category, topic, source, text, cards):
    for child in walk(node):
        if child.kind == "unknown" or child.duplicates():
            raise ValueError(f"{key}: unsupported expression or duplicate fields")
    requirement = node.get("Requirement")
    prerequisite = literal(requirement)
    record_source = {
        **source, "line_start": node.line_start, "line_end": node.line_end,
        "definition_sha256": hashlib.sha256(text[node.start:node.end].encode()).hexdigest(),
        "url": source["url"] + f"#L{node.line_start}-L{node.line_end}",
    }
    identity = stable_id(source["repository"], source["path"], category, key)
    rewards = literal(node.get("Rewards")) or {}
    return {
        "id": identity, "definition_id": identity + "@" + source["commit"],
        "source_key": key, "category": category, "topic": topic,
        "name": node.scalar("Name"),
        "objective": {"stat": literal(node.get("Stat")),
                      "amount": node.scalar("Amount"),
                      "source_type": node.scalar("Type"),
                      "is_addition": node.scalar("IsAddition")},
        "prerequisite": {"source_key": prerequisite, "quest_id": None,
                         "declaration": "ABSENT" if requirement is None else
                         ("EXPLICIT_NIL" if prerequisite is None else "EXPLICIT_VALUE")},
        "flags": {"starter_quest": node.scalar("StarterQuest"),
                  "cant_redeem": node.scalar("CantRedeem")},
        "rewards": rewards, "reward_card_refs": resolve_reward_cards(
            rewards, cards, source["repository"], source["commit"]),
        "status": {"release": "UNKNOWN", "verification": "SOURCE_SNAPSHOT_ONLY",
                   "current_availability": "UNKNOWN"},
        "source": record_source,
        "unresolved": ["CURRENT_REWARDS_AND_AVAILABILITY_UNVERIFIED",
                       "QUEST_PREREQUISITE_IS_NOT_PROOF_OF_NPC_BATTLE_UNLOCK"],
    }


def build_dataset(manifest, source_texts, cards):
    tree = {item["path"]: item for item in manifest["tree"] if item["type"] == "blob"}
    modules = {}
    for path in dict.fromkeys(item[0] for item in SELECTION):
        text = source_texts[path]
        data = text.encode("utf-8")
        if git_blob_sha(data) != tree[path]["sha"] or len(data) != tree[path]["size"]:
            raise ValueError("Source does not match pinned manifest: " + path)
        modules[path], issues = read_module(text)
        if issues or modules[path].duplicates():
            raise ValueError("Unsupported Lua expressions: " + path)
    records = []
    for path, category, topic, keys in SELECTION:
        module = modules[path]
        container = module.get(category) if category else module
        if container is None or container.kind != "table" or container.duplicates():
            raise ValueError("Missing or ambiguous source category: " + str(category))
        source = {"repository": manifest["repository"], "commit": manifest["commit"],
                  "path": path, "blob_sha": tree[path]["sha"],
                  "size_bytes": tree[path]["size"], "checked_on": manifest["retrieved_on"],
                  "authority": "UNOFFICIAL_PLAYTEST_REMAKE_SNAPSHOT",
                  "url": f"https://github.com/{manifest['repository']}/blob/{manifest['commit']}/{quote(path, safe='/')}"}
        for key in keys:
            node = container.get(key)
            if node is None or node.kind != "table":
                raise ValueError("Selected quest is absent: " + key)
            records.append(make_record(node, key=key, category=category or "Special",
                                       topic=topic, source=source, text=source_texts[path], cards=cards))
    by_key = {record["source_key"]: record for record in records}
    for record in records:
        requirement = record["prerequisite"]["source_key"]
        if requirement in by_key:
            record["prerequisite"]["quest_id"] = by_key[requirement]["id"]
    return {"schema_version": "1.0.0", "dataset_id": "quests-i0mu-66ae8cd",
            "repository": manifest["repository"], "commit": manifest["commit"],
            "checked_on": manifest["retrieved_on"],
            "coverage": {"kind": "REVIEWED_SELECTION", "quest_count": len(records),
                         "complete_quest_catalogue": False, "verified_current_quests": 0},
            "records": records}


def validate_dataset(dataset, manifest, cards):
    """Validate identity, provenance, statuses, references and literal facts."""
    errors = []
    if not isinstance(dataset, dict):
        return ["Acquisition dataset must be an object"]
    if dataset.get("commit") != manifest["commit"] or dataset.get("repository") != manifest["repository"]:
        errors.append("Acquisition dataset differs from its pinned source")
    records = dataset.get("records", [])
    if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
        return errors + ["Acquisition records must be objects in a list"]
    for record in records:
        if any(not isinstance(record.get(key), dict) for key in ("source", "objective", "prerequisite", "rewards", "status")):
            return errors + ["Acquisition record has malformed structured fields"]
        if any(not isinstance(record.get(key), str) for key in ("source_key", "category", "id", "definition_id")) or not isinstance(record["source"].get("path"), str):
            return errors + ["Acquisition record has malformed identity fields"]
    expected_keys = {(path, category or "Special", key) for path, category, _, keys in SELECTION for key in keys}
    actual_keys = {(r.get("source", {}).get("path"), r.get("category"), r.get("source_key")) for r in records}
    if actual_keys != expected_keys or len(records) != len(expected_keys):
        errors.append("Acquisition selection has missing, extra or duplicate quest records")
    if dataset.get("coverage") != {"kind": "REVIEWED_SELECTION", "quest_count": len(records),
                                   "complete_quest_catalogue": False, "verified_current_quests": 0}:
        errors.append("Acquisition coverage or current-verification claims are inconsistent")
    tree = {item["path"]: item for item in manifest["tree"] if item["type"] == "blob"}
    by_id = {r.get("id"): r for r in records}
    by_key = {r.get("source_key"): r for r in records}
    if len(by_id) != len(records):
        errors.append("Duplicate acquisition stable IDs")
    for record in records:
        key = record.get("source_key", "<missing>")
        source = record.get("source", {})
        path = source.get("path")
        entry = tree.get(path)
        identity = stable_id(manifest["repository"], path, record.get("category"), key)
        if record.get("id") != identity or record.get("definition_id") != identity + "@" + manifest["commit"]:
            errors.append(key + ": invalid stable identity or version")
        if not entry or source.get("blob_sha") != entry["sha"] or source.get("size_bytes") != entry["size"]:
            errors.append(key + ": source blob is not pinned")
        if source.get("commit") != manifest["commit"] or source.get("repository") != manifest["repository"]:
            errors.append(key + ": source version differs from dataset")
        if source.get("checked_on") != manifest["retrieved_on"] or source.get("authority") != "UNOFFICIAL_PLAYTEST_REMAKE_SNAPSHOT":
            errors.append(key + ": source date or authority was changed")
        start, end = source.get("line_start"), source.get("line_end")
        if type(start) is not int or type(end) is not int or start < 1 or end < start:
            errors.append(key + ": invalid source span")
        expected_url = f"https://github.com/{manifest['repository']}/blob/{manifest['commit']}/{quote(str(path), safe='/')}#L{start}-L{end}"
        if source.get("url") != expected_url or not re.fullmatch(r"[a-f0-9]{64}", source.get("definition_sha256", "")):
            errors.append(key + ": invalid source link or definition hash")
        if record.get("status") != {"release": "UNKNOWN", "verification": "SOURCE_SNAPSHOT_ONLY", "current_availability": "UNKNOWN"}:
            errors.append(key + ": historical quest was promoted without independent evidence")
        objective = record.get("objective", {})
        if type(objective.get("amount")) is not int or objective["amount"] < 1:
            errors.append(key + ": invalid objective threshold")
        stat = objective.get("stat")
        if not isinstance(stat, str) and not (isinstance(stat, dict) and stat and all(isinstance(k, str) and type(v) is int and v > 0 for k, v in stat.items())):
            errors.append(key + ": invalid objective stat")
        prerequisite = record.get("prerequisite", {})
        declared = prerequisite.get("declaration")
        target = by_key.get(prerequisite.get("source_key"))
        expected_id = target["id"] if target else None
        if declared not in {"ABSENT", "EXPLICIT_NIL", "EXPLICIT_VALUE"} or prerequisite.get("quest_id") != expected_id:
            errors.append(key + ": invalid prerequisite declaration or reference")
        if (declared == "EXPLICIT_VALUE") != isinstance(prerequisite.get("source_key"), str):
            errors.append(key + ": absent prerequisite was inferred as a requirement")
        rewards = record.get("rewards", {})
        if not isinstance(rewards, dict):
            errors.append(key + ": invalid rewards")
            continue
        for category in ("Cards", "Packs", "Currency", "Stat"):
            values = rewards.get(category, {})
            if not isinstance(values, dict) or any(type(v) is not int or v < 0 for v in values.values()):
                errors.append(key + ": invalid reward quantities in " + category)
        if "BloxBux" in rewards and (type(rewards["BloxBux"]) is not int or rewards["BloxBux"] < 0):
            errors.append(key + ": invalid BloxBux reward")
        if isinstance(rewards.get("Cards", {}), dict) and record.get("reward_card_refs") != resolve_reward_cards(
                rewards, cards, manifest["repository"], manifest["commit"]):
            errors.append(key + ": reward card identities do not match the catalogue")
    return errors


def validate_acquisition(root=ROOT, card_records=None):
    root = Path(root)
    try:
        raw = (root / SNAPSHOT).read_bytes()
        dataset = json.loads(raw)
        manifest = json.loads((root / "sources/manifests/i0mu-tree.json").read_text(encoding="utf-8"))
        cards = card_records if card_records is not None else load_cards(root / "database/cards")
        errors = validate_dataset(dataset, manifest, cards)
        receipt = json.loads((root / RECEIPT).read_text(encoding="utf-8"))
        if receipt.get("output") != SNAPSHOT or receipt.get("output_sha256") != hashlib.sha256(raw).hexdigest():
            errors.append("Acquisition snapshot changed without matching import receipt")
        if receipt.get("quest_count") != len(dataset.get("records", [])) or receipt.get("commit") != manifest["commit"]:
            errors.append("Acquisition receipt has inconsistent counts or version")
        return errors
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return ["Acquisition data cannot be validated: " + str(exc)]


def write_immutable(path, text):
    path = Path(path)
    if path.exists() and path.read_text(encoding="utf-8") != text:
        raise ValueError("Refusing to overwrite a different immutable quest snapshot: " + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def render_index(dataset):
    lines = ["# Pinned quest facts", "",
             "Generated by `python3 tools/acquisition.py wiki` from the [canonical acquisition dataset](../../" + SNAPSHOT + ").",
             "", f"These {len(dataset['records'])} selected definitions are **SOURCE_SNAPSHOT_ONLY**, from the November 11, 2026 unofficial playtesting-remake snapshot. Current availability, reward quantities and NPC battle unlock conditions remain unverified.", "",
             "Guides: [Beginner Tasks](beginner-tasks.md) · [Duelist Devil](duelist-devil.md) · [Demon Wars rewards](demon-wars-faction-rewards.md).", ""]
    for topic in dict.fromkeys(record["topic"] for record in dataset["records"]):
        lines += ["## " + topic.replace("_", " ").title(), ""]
        for record in (r for r in dataset["records"] if r["topic"] == topic):
            lines += ["### " + record["source_key"], "", "Stable ID: `" + record["id"] + "`. " +
                      ("Source display name: **" + record["name"] + "**. " if record["name"] else "") +
                      "[Pinned definition](" + record["source"]["url"] + ").", ""]
            stat = record["objective"]["stat"]
            if isinstance(stat, str):
                lines += [f"Recorded stat: `{stat}`; threshold: **{record['objective']['amount']}**.", ""]
            else:
                lines += ["Recorded objective stats:", "", "| Stat | Required amount |", "| --- | ---: |"]
                lines += [f"| `{key}` | {amount} |" for key, amount in stat.items()]
                lines.append("")
            requirement = record["prerequisite"]
            if requirement["source_key"]:
                key = requirement["source_key"]
                lines += [f"Declared prerequisite: [{key}](#{key.lower()}).", ""]
            else:
                lines += ["Prerequisite declaration: `" + requirement["declaration"] + "`; no prerequisite is invented from list order.", ""]
            rewards = record["rewards"]
            reward_parts = []
            if "BloxBux" in rewards:
                reward_parts.append(str(rewards["BloxBux"]) + " BloxBux")
            for kind in ("Packs", "Cards", "Currency", "Stat"):
                if rewards.get(kind):
                    reward_parts.append(kind + ": " + "; ".join(f"{key} × {count}" for key, count in rewards[kind].items()))
            ranks = rewards.get("Ranks")
            if ranks:
                reward_parts.append(f"{len(ranks)} rank title(s)")
            lines += ["Recorded rewards: " + ". ".join(reward_parts) + ".", ""]
            for ref in record["reward_card_refs"]:
                if ref["wiki_card_id"]:
                    lines += [f"Card identity: [{ref['source_key']}](../cards/{ref['wiki_card_id']}.md), source variant ID `{ref['card_id']}`.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    importer = sub.add_parser("import", help="Safely import the selected pinned definitions")
    importer.add_argument("--cache", type=Path, default=ROOT / ".cache/i0mu")
    importer.add_argument("--fetch", action="store_true", help="Download the two pinned input modules if absent")
    search = sub.add_parser("search", help="Search quest keys, stats, rewards and exact card identities")
    search.add_argument("query")
    search.add_argument("--json", action="store_true")
    show = sub.add_parser("show", help="Show one exact quest key or stable ID")
    show.add_argument("query")
    sub.add_parser("validate")
    sub.add_parser("wiki", help="Rebuild the generated quest facts index")
    args = parser.parse_args()
    if args.command == "import":
        manifest = json.loads((ROOT / "sources/manifests/i0mu-tree.json").read_text(encoding="utf-8"))
        texts = {}
        tree = {entry["path"]: entry for entry in manifest["tree"]}
        for path in dict.fromkeys(item[0] for item in SELECTION):
            cache_path = args.cache / path
            if not cache_path.exists() and args.fetch:
                url = f"https://raw.githubusercontent.com/{manifest['repository']}/{manifest['commit']}/{quote(path, safe='/')}"
                with urllib.request.urlopen(url, timeout=30) as response:
                    data = response.read(2_000_001)
                if len(data) > 2_000_000 or git_blob_sha(data) != tree[path]["sha"]:
                    raise ValueError("Downloaded source does not match pin: " + path)
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                cache_path.write_bytes(data)
            texts[path] = cache_path.read_bytes().decode("utf-8")
        cards = load_cards()
        dataset = build_dataset(manifest, texts, cards)
        errors = validate_dataset(dataset, manifest, cards)
        if errors:
            raise ValueError("; ".join(errors))
        text = json.dumps(dataset, ensure_ascii=False, indent=2) + "\n"
        write_immutable(ROOT / SNAPSHOT, text)
        receipt = {"schema_version": "1.0.0", "commit": manifest["commit"],
                   "output": SNAPSHOT, "output_sha256": hashlib.sha256(text.encode()).hexdigest(),
                   "quest_count": len(dataset["records"]),
                   "verified_input_blobs": [{"path": path, "blob_sha": tree[path]["sha"]}
                                            for path in texts]}
        write_immutable(ROOT / RECEIPT, json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({"quest_records": len(dataset["records"]), "output": SNAPSHOT}))
        return 0
    if args.command == "validate":
        errors = validate_acquisition()
        print(json.dumps({"valid": not errors, "errors": errors}, indent=2))
        return bool(errors)
    dataset = json.loads((ROOT / SNAPSHOT).read_text(encoding="utf-8"))
    if args.command == "wiki":
        errors = validate_acquisition()
        if errors:
            raise ValueError("; ".join(errors))
        destination = ROOT / INDEX
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(render_index(dataset).encode("utf-8"))
        print(INDEX)
        return 0
    if args.command == "show":
        matches = [r for r in dataset["records"] if args.query in (r["source_key"], r["id"], r["definition_id"])]
        if len(matches) != 1:
            raise ValueError("Expected exactly one quest match; found " + str(len(matches)))
        print(json.dumps(matches[0], ensure_ascii=False, indent=2))
        return 0
    query = args.query.casefold()
    matches = [record for record in dataset["records"]
               if query in json.dumps({key: record[key] for key in
                                      ("source_key", "name", "objective", "rewards", "reward_card_refs")}, ensure_ascii=False).casefold()]
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    else:
        for record in matches:
            print(f"{record['source_key']} | {record['name'] or record['topic']} | SOURCE_SNAPSHOT_ONLY | {record['id']}")
            print(record["source"]["url"])
        print(f"{len(matches)} match(es); current availability and rewards are unverified.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
