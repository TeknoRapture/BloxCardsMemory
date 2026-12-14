"""Shared read-only helpers for immutable card snapshot records."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def load_cards(directory=None):
    directory = Path(directory) if directory else ROOT / "database/cards"
    records = []
    for file in sorted(directory.rglob("*.jsonl")):
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip():
                record = json.loads(line)
                record["_record_file"] = file.relative_to(ROOT).as_posix() if file.is_relative_to(ROOT) else str(file)
                record["_record_line"] = number
                records.append(record)
    return records


def public_record(record):
    return {key: value for key, value in record.items() if not key.startswith("_")}


def normalized(text):
    return re.sub(r"\s+", " ", str(text).strip()).casefold()


def exact_matches(records, query, source_keys=False):
    value = normalized(query)
    # Only stable IDs are globally unambiguous. A source key can equal another
    # card's display name; a deck exporter must opt into source-key semantics.
    primary = [r for r in records if value in {normalized(r["id"]), normalized(r["definition_id"])}]
    if primary:
        return primary
    if source_keys:
        return [r for r in records if value == normalized(r["source_key"])]
    return [r for r in records if value in {normalized(r["source_key"]), normalized(r["name"]), *(normalized(a) for a in r.get("aliases", []))}]


def is_variant(record):
    return bool(record.get("variant_of") or record.get("alternate_art", {}).get("parent_source_key"))


def wiki_card_id(record, by_id):
    parent = record.get("variant_of")
    if parent:
        return parent
    key = record.get("alternate_art", {}).get("parent_source_key")
    if key:
        parents = [r for r in by_id.values() if r["source_key"] == key and r["library"] == record["library"] and not is_variant(r)]
        if len(parents) == 1:
            return parents[0]["id"]
    return record["id"]
