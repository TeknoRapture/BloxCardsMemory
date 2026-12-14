#!/usr/bin/env python3
"""Search source metadata, inspect definitions, and analyze supplied deck exports."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from catalogue import ROOT, exact_matches, is_variant, load_cards, normalized, public_record


def parse_deck(text):
    """A pipe export or one card name per line; never infers inventory."""
    entries = text.strip().split("|") if "|" in text else text.strip().splitlines()
    counts = Counter(name.strip() for name in entries if name.strip())
    if not counts:
        raise ValueError("Deck export is empty")
    return counts


def validate_inventory(inventory):
    if inventory.get("coverage") not in {"unknown", "partial", "complete"} or not isinstance(inventory.get("cards"), list):
        raise ValueError("Inventory requires coverage unknown/partial/complete and a cards list")
    quantities = {}
    for entry in inventory["cards"]:
        if not isinstance(entry, dict):
            raise ValueError("Inventory entries must be objects")
        identity = entry.get("card_id") or entry.get("id") or entry.get("source_key")
        quantity = entry.get("quantity")
        if not isinstance(identity, str) or not identity.strip():
            raise ValueError("Inventory entry requires a card identity")
        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 0:
            raise ValueError("Inventory quantity must be a nonnegative integer for " + identity)
        if identity in quantities and quantities[identity] != quantity:
            raise ValueError("Conflicting inventory quantities for " + identity)
        quantities[identity] = quantity


def inventory_quantity(inventory, record, records=None):
    known = []
    for entry in inventory.get("cards", []):
        identity = entry.get("card_id") or entry.get("id")
        if not identity and entry.get("source_key"):
            candidates = [r for r in (records or []) if r["source_key"] == entry["source_key"] and (not entry.get("library") or r["library"] == entry["library"])]
            identities = {r["id"] for r in candidates}
            if len(identities) != 1:
                raise ValueError("Inventory source_key must resolve to one identity; use card_id or qualify its library: " + entry["source_key"])
            identity = next(iter(identities))
        if identity == record["id"]:
            quantity = entry.get("quantity")
            if isinstance(quantity, int) and not isinstance(quantity, bool) and quantity >= 0:
                known.append(quantity)
    if known:
        if len(set(known)) != 1:
            raise ValueError("Conflicting inventory quantities for " + record["source_key"])
        return known[0]
    return 0 if inventory.get("coverage") == "complete" else None


def inspect_deck(counts, records, inventory=None, source_keys=False):
    if inventory is not None:
        validate_inventory(inventory)
    rows = []
    resolved = {}
    for name, copies in sorted(counts.items(), key=lambda x: x[0].casefold()):
        matches = exact_matches(records, name, source_keys=source_keys)
        row = {"input": name, "copies": copies, "resolution": "resolved" if len(matches) == 1 else ("unknown" if not matches else "ambiguous")}
        if len(matches) == 1:
            record = matches[0]
            if record["id"] in resolved:
                existing, _ = resolved[record["id"]]
                existing["copies"] += copies
                existing["inputs"].append({"name": name, "copies": copies})
                continue
            row["inputs"] = [{"name": name, "copies": copies}]
            row.update({"card_id": record["id"], "source_key": record["source_key"], "status": record["status"], "costs": record.get("costs", {}), "source_url": record["source"]["url"]})
            resolved[record["id"]] = (row, record)
        else:
            row["candidates"] = [{"id": r["id"], "source_key": r["source_key"], "library": r["library"]} for r in matches]
        rows.append(row)
    if inventory is not None:
        for row, record in resolved.values():
            owned = inventory_quantity(inventory, record, records)
            row["owned"] = owned
            row["shortfall"] = None if owned is None else max(0, row["copies"] - owned)
            row["ownership_status"] = "unknown" if owned is None else "quantity_recorded"
    return {"total_cards": sum(counts.values()), "distinct_inputs": len(counts), "rows": rows,
            "legality": "NOT_EVALUATED", "warning": "Source-snapshot lookup only. No live legality, acquisition, win rate, or complete inventory is inferred."}


def graph_walk(graph, start, depth=1):
    labels = {node["id"]: node for node in graph["nodes"]}
    ids = {node["id"] for node in graph["nodes"] if normalized(start) in {normalized(node["id"]), normalized(node["label"]), normalized(node.get("source_key", ""))}}
    if not ids:
        raise ValueError("No exact graph node matches " + start)
    seen = set(ids)
    selected = []
    for _ in range(depth):
        new = set()
        for edge in graph["edges"]:
            if edge["from"] in ids or edge["to"] in ids:
                if edge not in selected:
                    selected.append(edge)
                new.update((edge["from"], edge["to"]))
        ids = new - seen
        seen.update(new)
    return {"nodes": [labels[id_] for id_ in sorted(seen)], "edges": selected,
            "warning": "Edges retain their evidence level and conditions. Traversal does not prove a combo or a live-game counter."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="Directory containing card JSONL shards")
    sub = parser.add_subparsers(dest="command", required=True)
    search = sub.add_parser("search", help="Search names, source keys, aliases, triggers, and operation names")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--library")
    search.add_argument("--color")
    search.add_argument("--release")
    search.add_argument("--current", action="store_true", help="Only independently VERIFIED_CURRENT records")
    search.add_argument("--include-variants", action="store_true")
    search.add_argument("--limit", type=int, default=20)
    search.add_argument("--json", action="store_true")
    show = sub.add_parser("show")
    show.add_argument("identity")
    show.add_argument("--source-keys", action="store_true", help="Interpret the lookup as an internal source key")
    deck = sub.add_parser("deck", help="Read a supplied pipe-delimited export; never updates inventory")
    deck.add_argument("file", type=Path)
    deck.add_argument("--collection", type=Path)
    deck.add_argument("--source-keys", action="store_true", help="Use only for exports known to contain internal source keys")
    graph = sub.add_parser("graph")
    graph.add_argument("identity")
    graph.add_argument("--depth", type=int, choices=range(1, 5), default=1)
    args = parser.parse_args()
    if args.command == "graph":
        data = json.loads((ROOT / "relationships/graph/debt-seed.json").read_text(encoding="utf-8"))
        print(json.dumps(graph_walk(data, args.identity, args.depth), ensure_ascii=False, indent=2))
        return 0
    records = load_cards(args.data)
    if not records:
        raise ValueError("No card records. Run the documented import first.")
    if args.command == "show":
        matches = exact_matches(records, args.identity, source_keys=args.source_keys)
        print(json.dumps({"matches": [public_record(r) for r in matches], "ambiguous": len(matches) > 1}, ensure_ascii=False, indent=2))
        return 0 if matches else 1
    if args.command == "deck":
        inventory = json.loads(args.collection.read_text(encoding="utf-8")) if args.collection else None
        result = inspect_deck(parse_deck(args.file.read_text(encoding="utf-8")), records, inventory, source_keys=args.source_keys)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.limit < 1:
        raise ValueError("Limit must be positive")
    query = normalized(args.query)
    matches = []
    for r in records:
        if not args.include_variants and is_variant(r):
            continue
        if args.library and normalized(r["library"]) != normalized(args.library):
            continue
        if args.color and normalized(r.get("color")) != normalized(args.color):
            continue
        if args.release and r["status"]["release"] != args.release:
            continue
        if args.current and r["status"]["verification"] != "VERIFIED_CURRENT":
            continue
        haystack = json.dumps([r["name"], r["source_key"], r.get("aliases", []), r.get("abilities", {})], ensure_ascii=False).casefold()
        if query in haystack:
            matches.append(r)
    matches.sort(key=lambda r: (normalized(r["name"]), r["id"]))
    if args.json:
        print(json.dumps({"total": len(matches), "shown": min(len(matches), args.limit), "records": [public_record(r) for r in matches[:args.limit]]}, ensure_ascii=False, indent=2))
    else:
        print(f"{len(matches)} matches; showing {min(len(matches), args.limit)}. Source metadata is not live verification.")
        for r in matches[:args.limit]:
            s = r["status"]
            print(f"{r['source_key']} | {r['library']} | {s['release']} | {s['verification']} | {s['scope']} | {r['id']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError) as exc:
        print("Error: " + str(exc), file=sys.stderr)
        sys.exit(2)
