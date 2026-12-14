#!/usr/bin/env python3
"""Validate schemas, provenance, playtest status, identity links, and wiki targets."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

from catalogue import ROOT, is_variant, load_cards
from cards import validate_inventory
from evidence import load_evidence, validate_evidence
from acquisition import validate_acquisition


def main():
    try:
        import jsonschema
    except ImportError:
        print("Install validation dependency: python3 -m pip install -r requirements-dev.txt", file=sys.stderr)
        return 2
    errors = []
    schema = json.loads((ROOT / "database/schemas/card.schema.json").read_text(encoding="utf-8"))
    validator_type = jsonschema.validators.validator_for(schema)
    validator_type.check_schema(schema)
    validator = validator_type(schema)
    records = load_cards()
    if not records:
        errors.append("No imported card records")
    report = json.loads((ROOT / "sources/manifests/import-report.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "sources/manifests/i0mu-tree.json").read_text(encoding="utf-8"))
    source_tree = {f["path"]: f for f in manifest["tree"] if f["type"] == "blob"}
    ids = {r["id"] for r in records}
    definitions = Counter(r["definition_id"] for r in records)
    for definition, count in definitions.items():
        if count != 1:
            errors.append(f"Duplicate definition ID: {definition}")
    identity_keys = {}
    for record in records:
        canonical = {k: v for k, v in record.items() if not k.startswith("_")}
        for problem in validator.iter_errors(canonical):
            errors.append(f"{record['id']} schema {list(problem.path)}: {problem.message}")
        key = (record["source"]["repository"], record["source"]["path"], record["source_key"])
        previous = identity_keys.setdefault(record["id"], key)
        if previous != key:
            errors.append(f"Stable identity reused for distinct source keys: {record['id']}")
        source = record["source"]
        expected = source_tree.get(source["path"])
        if source["commit"] == manifest["commit"] and (not expected or expected["sha"] != source["blob_sha"]):
            errors.append(f"Source blob not in pinned tree: {record['definition_id']}")
        if source["line_start"] < 1 or source["line_end"] < source["line_start"]:
            errors.append(f"Invalid source lines: {record['definition_id']}")
        if source["commit"] not in source["url"]:
            errors.append(f"Unpinned card URL: {record['definition_id']}")
        provenance = record.get("flag_provenance", {})
        playtest = record["library"] == "DWFuture" or record.get("flags", {}).get("PlayTest") is True or any(provenance.get(section, {}).get("PlayTest") is True for section in ("declared", "library"))
        if source["commit"] == manifest["commit"] and playtest and record["status"]["release"] != "UNRELEASED_PLAYTEST":
            errors.append(f"Playtest status lost: {record['definition_id']}")
        if record.get("variant_of") and record["variant_of"] not in ids:
            errors.append(f"Unresolved parent identity: {record['definition_id']}")
    for entry in report.get("libraries", []):
        file = ROOT / entry["output"]
        if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest() != entry["output_sha256"]:
            errors.append("Imported shard changed without matching provenance report: " + entry["output"])
        if entry.get("parse_issues") or entry.get("settings_parse_issues"):
            errors.append("Unresolved parser issues in " + entry["library"])
    if report.get("coverage", {}).get("total_source_records") != len(records):
        errors.append("Import-report total does not match card records")
    for file in sorted((ROOT / "collections").rglob("inventory.json")):
        try:
            validate_inventory(json.loads(file.read_text(encoding="utf-8")), records)
        except ValueError as exc:
            errors.append(str(file.relative_to(ROOT)) + ": " + str(exc))
    evidence = load_evidence()
    errors.extend(validate_evidence(evidence, records))
    errors.extend(validate_acquisition(root=ROOT, card_records=records))
    evidence_by_id = {item["id"]: item for item in evidence}
    web_manifest = json.loads((ROOT / "sources/manifests/current-web-evidence-2026-12-14.json").read_text(encoding="utf-8"))
    web_records = web_manifest["records"]
    if web_manifest["text_revision_count"] != len(web_records) or len({item["revision_id"] for item in web_records}) != len(web_records):
        errors.append("Wiki research manifest count or unique revision IDs disagree")
    for reference in web_records:
        item = evidence_by_id.get(reference["evidence_id"])
        expected_path = "database/evidence/records/" + reference["evidence_id"] + ".json"
        if reference["evidence_path"] != expected_path or not (ROOT / expected_path).is_file() or item is None:
            errors.append("Wiki manifest evidence reference is unresolved: " + reference["title"])
            continue
        source = item["source"]
        expected = (str(reference["revision_id"]), reference["revision_timestamp"], reference["revision_url"], reference["wikitext_sha256"])
        actual = (source["revision"], source["updated_at"], source["url"], source["content_sha256"])
        if actual != expected or source["authority"] != "COMMUNITY_WIKI" or item["subject"]["name"] != reference["title"]:
            errors.append("Wiki manifest provenance disagrees with evidence: " + reference["title"])
    graph_path = ROOT / "relationships/graph/debt-seed.json"
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    node_ids = [node["id"] for node in graph["nodes"]]
    if len(set(node_ids)) != len(node_ids):
        errors.append("Duplicate graph node IDs")
    for edge in graph["edges"]:
        if edge["from"] not in node_ids or edge["to"] not in node_ids:
            errors.append("Dangling graph edge " + edge.get("id", ""))
        for required in ("relation", "conditions", "evidence_level", "source_url"):
            if required not in edge:
                errors.append(f"Graph edge missing {required}: {edge.get('id', '')}")
    for node in graph["nodes"]:
        if node["kind"] == "card":
            found = [r for r in records if not is_variant(r) and r["source_key"] == node.get("source_key") and r["library"] == node.get("source_library")]
            if len(found) != 1:
                errors.append("Unresolved graph card: " + node["id"])
            elif found[0]["status"]["release"] != node.get("release_status"):
                errors.append("Graph release status disagrees with source record: " + node["id"])
            elif node.get("card_id") != found[0]["id"] or node.get("definition_id") != found[0]["definition_id"]:
                errors.append("Graph canonical identity disagrees with source record: " + node["id"])
    # Code fences may contain intentionally illustrative paths. Validate actual
    # Markdown inline-link file targets; anchors are not interpreted as files.
    link_count = 0
    for file in sorted(ROOT.rglob("*.md")):
        if any(part in {".cache", ".git", ".venv"} for part in file.relative_to(ROOT).parts):
            continue
        content = re.sub(r"```.*?```", "", file.read_text(encoding="utf-8"), flags=re.S)
        for target in re.findall(r"(?<!\\)\]\(([^\s)]+)(?:\s+\"[^\"]*\")?\)", content):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                continue
            local = unquote(target.split("#", 1)[0])
            if not local:
                continue
            link_count += 1
            resolved = (file.parent / local).resolve()
            if not resolved.is_relative_to(ROOT) or not resolved.exists():
                errors.append(f"Broken relative link: {file.relative_to(ROOT)} -> {target}")
    build_path = ROOT / "sources/manifests/wiki-build.json"
    if build_path.exists():
        build = json.loads(build_path.read_text(encoding="utf-8"))
        if build["card_pages"] != len({r["id"] for r in records if not is_variant(r)}):
            errors.append("Wiki card-page count disagrees with catalogue")
        if build.get("evidence_pages", 0) != len(evidence):
            errors.append("Wiki evidence-page count disagrees with ledger")
        for relative in build["paths"]:
            if not (ROOT / relative).is_file():
                errors.append("Missing generated page: " + relative)
    else:
        errors.append("Wiki generation manifest missing")
    output = {"valid": not errors, "card_records": len(records), "top_level_records": sum(not is_variant(r) for r in records),
              "relative_links_checked": link_count, "graph_nodes": len(graph["nodes"]), "graph_edges": len(graph["edges"]),
              "evidence_records": len(evidence),
              "acquisition_records": len(json.loads((ROOT / "database/acquisition/i0mu-66ae8cd-quests.json").read_text(encoding="utf-8"))["records"]),
              "errors": errors[:100], "error_count": len(errors)}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
