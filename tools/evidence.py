#!/usr/bin/env python3
"""Read dated claims without promoting or overwriting source definitions."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

from cards import parse_deck
from catalogue import ROOT, exact_matches, load_cards, normalized

WARNING = ("Evidence is a dated claim, not a current rules overlay. Name matches are "
           "candidate links; source snapshots, player ownership, legality and live "
           "verification remain unchanged.")
COMPARABLE_FIELDS = {"color", "rarity", "card_type", "costs", "stats.health", "stats.power"}
OBSERVATION_VERIFICATIONS = {"OBSERVED_SINGLE_GAME", "REPRODUCED_OBSERVATION"}


def comparable_value_valid(field, value):
    """Enforce the small typed subset the comparison tool can interpret."""
    if value is None:
        return True

    def number(item):
        return type(item) is int or (type(item) is float and math.isfinite(item))

    if field in {"stats.health", "stats.power"}:
        return number(value)
    if field in {"color", "rarity", "card_type"}:
        return isinstance(value, str) and bool(value.strip())
    if field == "costs":
        return isinstance(value, dict) and all(isinstance(key, str) and key.strip()
                                              and (cost is None or number(cost)) for key, cost in value.items())
    return True


def unknown_comparable_value(value):
    """A missing cost amount leaves the complete cost comparison unresolved."""
    return value is None or (isinstance(value, dict) and any(cost is None for cost in value.values()))


def deck_contents_counts(contents):
    """Count exact supplied names without resolving identities or ownership."""
    if not isinstance(contents, list):
        raise ValueError("deck.contents must be a list of name/copies objects")
    counts = Counter()
    for entry in contents:
        if not isinstance(entry, dict) or set(entry) != {"name", "copies"}:
            raise ValueError("deck.contents entries require exactly name and copies")
        if not isinstance(entry["name"], str) or not entry["name"].strip():
            raise ValueError("deck.contents names must be nonempty strings")
        if type(entry["copies"]) is not int or entry["copies"] <= 0:
            raise ValueError("deck.contents copies must be positive integers, excluding booleans")
        counts[entry["name"]] += entry["copies"]
    return counts


def load_evidence(directory=None):
    directory = Path(directory) if directory else ROOT / "database/evidence/records"
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(directory.glob("*.json"))]


def evidence_matches(evidence, query, cards=()):
    """Resolve an exact subject, evidence ID, or linked source identity."""
    value = normalized(query)
    identities = {record["id"] for record in exact_matches(cards, query)}
    return [item for item in evidence if value in {normalized(item["id"]), normalized(item["subject"]["name"])}
            or any(link["card_id"] in identities or value in {normalized(link["card_id"]), normalized(link["definition_id"])}
                   for link in item["card_links"])]


def compare_claims(item, cards):
    """Compare only structured metadata; prose and raw cost notation stay opaque."""
    by_definition = {record["definition_id"]: record for record in cards}
    comparisons = []
    for link in item["card_links"]:
        snapshot = by_definition.get(link["definition_id"])
        if snapshot is None:
            continue
        for claim in item["claims"]:
            field = claim["field"]
            current = snapshot
            if field not in COMPARABLE_FIELDS:
                comparisons.append({"definition_id": link["definition_id"], "identity_match": link["identity_match"],
                                    "field": field, "result": "NOT_STRUCTURALLY_COMPARABLE", "claim": claim["value"]})
                continue
            for key in field.split("."):
                current = current.get(key) if isinstance(current, dict) else None
            if not comparable_value_valid(field, claim["value"]):
                raise ValueError("Invalid comparable claim value for " + field)
            if not comparable_value_valid(field, current):
                raise ValueError("Invalid comparable snapshot value for " + field)
            claim_unknown = unknown_comparable_value(claim["value"])
            snapshot_unknown = unknown_comparable_value(current)
            if claim_unknown and snapshot_unknown:
                result = "UNKNOWN_BOTH_VALUES"
            elif claim_unknown:
                result = "UNKNOWN_CLAIM_VALUE"
            elif snapshot_unknown:
                result = "UNKNOWN_SNAPSHOT_VALUE"
            else:
                result = "AGREES_WITH_SNAPSHOT" if current == claim["value"] else "DIFFERS_FROM_SNAPSHOT"
            comparisons.append({"definition_id": link["definition_id"], "identity_match": link["identity_match"],
                                "field": field, "snapshot": current, "claim": claim["value"], "result": result})
    return comparisons


def validate_evidence(evidence, cards, root=ROOT):
    """Validate references and evidence boundaries, never interpret claims as rules."""
    import jsonschema

    schema = json.loads((ROOT / "database/schemas/evidence.schema.json").read_text(encoding="utf-8"))
    validator_type = jsonschema.validators.validator_for(schema)
    validator_type.check_schema(schema)
    validator = validator_type(schema, format_checker=jsonschema.FormatChecker())
    errors = []
    valid_items = []
    for index, item in enumerate(evidence):
        problems = sorted(validator.iter_errors(item), key=lambda p: str(list(p.path)))
        label = item.get("id", str(index)) if isinstance(item, dict) else str(index)
        errors.extend(f"{label} evidence schema {list(problem.path)}: {problem.message}" for problem in problems)
        if not problems:
            valid_items.append(item)
    ids = Counter(item["id"] for item in valid_items)
    errors.extend("Duplicate evidence ID: " + identity for identity, count in ids.items() if count != 1)
    definitions = {record["definition_id"]: record for record in cards}
    root = Path(root).resolve()
    for item in valid_items:
        prefix = item["id"] + ": "
        source = item["source"]
        authority = source["authority"]
        if authority == "COMMUNITY_WIKI":
            if not all(source.get(key) for key in ("url", "revision", "updated_at", "content_sha256")):
                errors.append(prefix + "Community wiki evidence needs revision, date, URL and content hash")
            else:
                try:
                    revisions = parse_qs(urlsplit(source["url"]).query, keep_blank_values=True).get("oldid")
                except ValueError:
                    revisions = None
                if revisions != [source["revision"]]:
                    errors.append(prefix + "Wiki URL must pin its exact revision once")
        if authority != "USER_REPORT" and not source["url"]:
            errors.append(prefix + "External evidence needs a source URL")
        if authority == "USER_REPORT" and (item["verification"] != "USER_REPORTED" or not source["observed_at"]):
            errors.append(prefix + "User reports need USER_REPORTED and their original observation time")
        execution_claim = any(claim["basis"] == "OBSERVED_EXECUTION" for claim in item["claims"])
        if item["verification"] in OBSERVATION_VERIFICATIONS or execution_claim:
            if authority != "RECORDED_GAMEPLAY" or not source["observed_at"] or not item["artifacts"]:
                errors.append(prefix + "Execution observations need recorded gameplay, timestamp and a hashed artifact")
        if execution_claim and item["verification"] not in OBSERVATION_VERIFICATIONS:
            errors.append(prefix + "Execution claims need an observation verification label")
        for claim in item["claims"]:
            if claim["field"] in COMPARABLE_FIELDS and not comparable_value_valid(claim["field"], claim["value"]):
                errors.append(prefix + "Invalid comparable claim value for " + claim["field"])
        fields = [claim["field"] for claim in item["claims"]]
        if len(fields) != len(set(fields)):
            errors.append(prefix + "Duplicate claim fields; separate conflicting observations")
        claims = {claim["field"]: claim["value"] for claim in item["claims"]}
        deck_counts = None
        if "deck.contents" in claims:
            try:
                deck_counts = deck_contents_counts(claims["deck.contents"])
            except ValueError as exc:
                errors.append(prefix + str(exc))
        for field in ("deck.total_cards", "deck.distinct_names"):
            if field in claims:
                value = claims[field]
                if type(value) is not int or value < 0:
                    errors.append(prefix + field + " must be a nonnegative integer, excluding booleans")
                elif deck_counts is not None:
                    expected = sum(deck_counts.values()) if field == "deck.total_cards" else len(deck_counts)
                    if value != expected:
                        errors.append(prefix + field + " disagrees with deck.contents")
        seen_links = set()
        for link in item["card_links"]:
            definition = definitions.get(link["definition_id"])
            if definition is None or definition["id"] != link["card_id"]:
                errors.append(prefix + "Unresolved or mismatched card/definition link")
            if link["definition_id"] in seen_links:
                errors.append(prefix + "Duplicate card definition link")
            seen_links.add(link["definition_id"])
        verified_artifacts = {}
        for artifact in item["artifacts"]:
            relative = Path(artifact["path"])
            path = (root / relative).resolve()
            if relative.is_absolute() or not path.is_relative_to(root) or any(part in {".git", ".cache"} for part in relative.parts):
                errors.append(prefix + "Artifact must be a persistent repository-relative file")
            elif not path.is_file():
                errors.append(prefix + "Artifact missing or hash mismatch: " + artifact["path"])
            else:
                data = path.read_bytes()
                if hashlib.sha256(data).hexdigest() != artifact["sha256"]:
                    errors.append(prefix + "Artifact missing or hash mismatch: " + artifact["path"])
                else:
                    verified_artifacts[artifact["path"]] = data
        if "deck.export_path" in claims:
            export_path = claims["deck.export_path"]
            if deck_counts is None:
                errors.append(prefix + "deck.export_path requires valid deck.contents for comparison")
            if export_path not in verified_artifacts:
                errors.append(prefix + "deck.export_path must reference a declared, verified hashed artifact")
            else:
                try:
                    exported_counts = parse_deck(verified_artifacts[export_path].decode("utf-8"))
                except (UnicodeDecodeError, ValueError) as exc:
                    errors.append(prefix + "Invalid deck export: " + str(exc))
                else:
                    if deck_counts is not None and exported_counts != deck_counts:
                        errors.append(prefix + "Deck export counts disagree with deck.contents")
        for previous in item["supersedes"]:
            if previous not in ids or previous == item["id"]:
                errors.append(prefix + "Invalid superseded evidence ID: " + previous)
    adjacency = {item["id"]: item["supersedes"] for item in valid_items}
    visiting, visited = set(), set()

    def visit(identity):
        if identity in visiting:
            return True
        if identity in visited:
            return False
        visiting.add(identity)
        cycle = any(visit(previous) for previous in adjacency.get(identity, []) if previous in adjacency)
        visiting.remove(identity)
        visited.add(identity)
        return cycle

    if any(visit(identity) for identity in adjacency):
        errors.append("Evidence supersession cycle")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    search = sub.add_parser("search", help="Search claim subjects, fields, summaries and source titles")
    search.add_argument("query", nargs="?", default="")
    for command in ("show", "compare"):
        sub.add_parser(command).add_argument("identity")
    sub.add_parser("validate")
    args = parser.parse_args()
    evidence, cards = load_evidence(), load_cards()
    if args.command == "validate":
        errors = validate_evidence(evidence, cards)
        print(json.dumps({"valid": not errors, "evidence_records": len(evidence), "errors": errors}, indent=2))
        return 1 if errors else 0
    if args.command == "search":
        query = normalized(args.query)
        found = [item for item in evidence if query in normalized(json.dumps(item, ensure_ascii=False))]
        result = [{"id": item["id"], "subject": item["subject"], "authority": item["source"]["authority"],
                   "revision": item["source"]["revision"], "verification": item["verification"]} for item in found]
    else:
        found = evidence_matches(evidence, args.identity, cards)
        result = [{"evidence": item, "comparisons": compare_claims(item, cards)} for item in found] if args.command == "compare" else found
    print(json.dumps({"total": len(found), "records": result, "warning": WARNING}, ensure_ascii=False, indent=2))
    return 0 if found or args.command == "search" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, ImportError) as exc:
        print("Error: " + str(exc), file=sys.stderr)
        sys.exit(2)
