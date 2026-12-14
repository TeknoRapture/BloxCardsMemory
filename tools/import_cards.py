"""Import source-versioned factual card metadata without running third-party Lua.

Raw source is deliberately kept outside version control. This importer exports
factual fields and references/hashes for ability logic; it does not republish
card descriptions, flavor text, or the game's implementation. It does not
establish current availability, legality, or runtime behavior.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import quote

try:
    from .lua_subset import Field, LuaReadError, Node, read_module, walk
except ImportError:
    from lua_subset import Field, LuaReadError, Node, read_module, walk


REPOSITORY = "I0MU/BloxCards"
SCHEMA_VERSION = "1.0.0"
IMPORTER_VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parents[1]
REFERENCE_FIELDS = {
    "Summonant", "Addant", "GenZoneSummonant", "Terrariant", "Transformant",
    "AddGenZoneant", "GenZoneAddant", "GraveAddant", "Equippant", "Cloneant",
    "Spiralant", "Zeitgeistant", "ReplaceCardNameant", "SpecialEffectant",
}
MECHANICAL_TEXT_FIELDS = {"Archetype", "Pack", "PackDisplayOverride", "RandomAddBypass"}
TEST_LIBRARIES = {"TEST_CARDS", "DSA2TestLibrary", "PBETempCards", "PLAYTESTCommCards", "BalancePatchHolder"}
RELEASE_STATUSES = {"UNKNOWN", "UNRELEASED_PLAYTEST", "RELEASED", "DEPRECATED"}
VERIFICATION_STATUSES = {"SOURCE_SNAPSHOT_ONLY", "VERIFIED_CURRENT", "USER_OBSERVED", "CONFLICTING"}
SCOPES = {"UNKNOWN", "TOKEN", "NPC_EXCLUSIVE", "TEST_ONLY"}


class ImportFailure(ValueError):
    """An import that cannot be represented reliably."""


def stable_card_id(path: str, key: str, repository: str = REPOSITORY) -> str:
    """Stable source identity, independent of snapshot, spelling of display name, and artwork."""
    payload = repository + "\0" + path + "\0" + key
    return "card-" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def json_text(value: Any, *, pretty: bool = False) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2 if pretty else None, separators=None if pretty else (",", ":"), allow_nan=False) + "\n"


def library_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _truthy(node: Node | None) -> bool:
    # Lua treats zero and the empty string as true.
    return node is not None and not (node.kind == "literal" and (node.value is None or node.value is False))


def _node_fields(node: Node) -> dict[str, Node]:
    return {entry.key: entry.value for entry in node.effective_fields() if isinstance(entry.key, str)}


def _merged_table(base: Node, override: Node, *, false_falls_back: bool = False) -> Node:
    fields = {entry.key: entry for entry in base.effective_fields() if not isinstance(entry.key, Node)}
    for entry in override.effective_fields():
        if isinstance(entry.key, Node):
            continue
        if false_falls_back and not _truthy(entry.value):
            continue
        fields[entry.key] = entry
    return Node("table", list(fields.values()), override.start, override.end, override.line_start, override.line_end)


def effective_base(card: Node, settings: Node | None) -> dict[str, Node]:
    """CardLibrary.TestPartLibrary assigns Settings over card fields, even false.

    A nil-valued field is absent from a Lua table and is not visited by pairs,
    so `AltCards = nil` inside Settings does not delete the card's AltCards.
    """
    result = _node_fields(card)
    if settings is not None:
        result.update(_node_fields(settings))
    return result


def effective_variant(parent: Node, variant: Node) -> dict[str, Node]:
    """Read the loader's alternate-art inheritance without executing it.

    TestCard builds alt art BEFORE library Settings are assigned to the parent.
    Missing/false card-level fields inherit the raw parent except ArtAnimation.
    A supplied Effect table uses only a shallow fallback to the parent's Effect.
    Nested Ability definitions are not recursively merged. Settings still count
    as playtest provenance for conservative availability classification.
    """
    result = _node_fields(variant)
    for name, value in _node_fields(parent).items():
        if name != "ArtAnimation" and not _truthy(result.get(name)):
            result[name] = value
    parent_effect = parent.get("Effect")
    variant_effect = variant.get("Effect")
    if parent_effect is not None and variant_effect is not None and parent_effect.kind == variant_effect.kind == "table":
        result["Effect"] = _merged_table(parent_effect, variant_effect)
    result.pop("AltCards", None)
    return result


def literal(node: Node | None, default: Any = None) -> Any:
    return node.value if node is not None and node.kind == "literal" else default


def _numeric(node: Node | None) -> int | float | None:
    value = literal(node)
    return value if type(value) in (int, float) else None


def _string(node: Node | None) -> str | None:
    value = literal(node)
    return value if isinstance(value, str) else None


def scalar_flags(nodes: dict[str, Node]) -> dict[str, bool]:
    return {key: value.value for key, value in sorted(nodes.items()) if value.kind == "literal" and type(value.value) is bool and key != "AltCards"}


def _costs(node: Node | None, unresolved: list[str], label: str = "Cost") -> dict[str, int | float | None] | None:
    if node is None:
        unresolved.append(label + ":MISSING")
        return None
    if node.kind != "table":
        unresolved.append(label + ":UNSUPPORTED_VALUE")
        return None
    result: dict[str, int | float | None] = {}
    for entry in node.effective_fields():
        if not isinstance(entry.key, str):
            unresolved.append(label + ":UNSUPPORTED_KEY")
            continue
        result[entry.key] = _numeric(entry.value)
        if result[entry.key] is None:
            unresolved.append(label + "." + entry.key + ":UNSUPPORTED_VALUE")
    return dict(sorted(result.items()))


def classify_type(nodes: dict[str, Node]) -> tuple[str, str]:
    if literal(nodes.get("Terrain")) is True:
        return "TERRAIN", "EXPLICIT_TERRAIN_FLAG"
    if literal(nodes.get("Gear")) is True:
        return "GEAR", "EXPLICIT_GEAR_FLAG"
    health, power = _numeric(nodes.get("Health")), _numeric(nodes.get("Power"))
    if health is None or power is None:
        return "UNKNOWN", "MISSING_OR_UNSUPPORTED_STATS"
    if health == power == 0:
        if literal(nodes.get("Token")) is True or literal(nodes.get("Rarity")) == "Token":
            return "UNKNOWN", "ZERO_STATS_TOKEN_SUBTYPE_UNRESOLVED"
        return "ACTION", "ZERO_STATS_HEURISTIC_NOT_RUNTIME_VERIFIED"
    return "FIGHTER", "NONZERO_STATS_HEURISTIC_NOT_RUNTIME_VERIFIED"


def classify_status(library: str, nodes: dict[str, Node], declared: Node, settings: Node | None, parent: Node | None) -> dict[str, str]:
    provenance_nodes = [_node_fields(declared), nodes]
    if settings is not None:
        provenance_nodes.append(_node_fields(settings))
    if parent is not None:
        provenance_nodes.append(_node_fields(parent))
    playtest = any(literal(part.get("PlayTest")) is True for part in provenance_nodes)
    test_library = library in TEST_LIBRARIES
    # DWFuture is always guarded even if a later file claims PlayTest=false.
    release = "UNRELEASED_PLAYTEST" if playtest or library == "DWFuture" or test_library else "UNKNOWN"
    if test_library:
        scope, scope_basis = "TEST_ONLY", "TEST_LIBRARY_NAME"
    elif literal(nodes.get("IsBotCard")) is True:
        scope, scope_basis = "NPC_EXCLUSIVE", "SOURCE_ISBOTCARD_FLAG"
    elif literal(nodes.get("Token")) is True or literal(nodes.get("Rarity")) == "Token":
        scope, scope_basis = "TOKEN", "SOURCE_TOKEN_FLAG_OR_RARITY"
    else:
        scope, scope_basis = "UNKNOWN", "CURRENT_AVAILABILITY_NOT_VERIFIED"
    return {
        "release": release,
        "verification": "SOURCE_SNAPSHOT_ONLY",
        "scope": scope,
        "scope_basis": scope_basis,
        "release_basis": "PLAYTEST_PROVENANCE_OR_TEST_LIBRARY" if release == "UNRELEASED_PLAYTEST" else "NO_INDEPENDENT_RELEASE_EVIDENCE",
    }


def _source_ref(node: Node, text: str) -> dict[str, Any]:
    return {"line_start": node.line_start, "line_end": node.line_end, "sha256": digest_bytes(text[node.start:node.end].encode("utf-8"))}


def ability_metadata(nodes: dict[str, Node], declared: Node, parent: Node | None, text: str) -> dict[str, Any]:
    effect = nodes.get("Effect")
    trigger_names: set[str] = set()
    operations: set[str] = set()
    legacy_types: set[str] = set()
    if effect is not None and effect.kind == "table":
        ability = effect.get("Ability")
        if ability is not None and ability.kind == "table":
            trigger_names.update(entry.key for entry in ability.effective_fields() if isinstance(entry.key, str))
        type_value = effect.scalar("Type")
        if isinstance(type_value, str):
            legacy_types.add(type_value)
        # Older definitions encode the operation directly as Effect.Power.
        # Restrict this scalar-string form to that known operation context:
        # nested MetaData.Power can instead be a stat binding such as Variable.
        legacy_operation = effect.scalar("Power")
        if isinstance(legacy_operation, str):
            operations.add(legacy_operation)
        for node in walk(effect):
            if node.kind != "table":
                continue
            power = node.get("Power")
            if power is None or power.kind != "table":
                continue
            direct = power.scalar(1)
            if isinstance(direct, str):
                operations.add(direct)
            for entry in power.effective_fields():
                if entry.value.kind == "table":
                    operation = entry.value.scalar(1)
                    if isinstance(operation, str):
                        operations.add(operation)
    direct_effect = declared.get("Effect")
    base_effect = parent.get("Effect") if parent is not None else None
    refs: list[dict[str, Any]] = []
    for node in (base_effect, direct_effect):
        if node is not None:
            ref = _source_ref(node, text)
            if ref not in refs:
                refs.append(ref)
    return {
        "normalization": "REFERENCE_ONLY",
        "triggers": sorted(trigger_names),
        "operations": sorted(operations),
        "legacy_types": sorted(legacy_types),
        "source_ref": refs[-1] if refs else None,
        "inherited_source_refs": refs[:-1],
        "execution_order_preserved_in": "PINNED_SOURCE_ONLY",
        "runtime_verified": False,
    }


def _table_issues(node: Node) -> list[str]:
    result: list[str] = []
    for sub in walk(node):
        if sub.kind == "unknown":
            result.append(f"UNSUPPORTED_EXPRESSION_AT_LINES_{sub.line_start}_{sub.line_end}")
        if sub.kind == "table":
            result.extend(f"DUPLICATE_FIELD_{key}_AT_LINE_{sub.line_start}" for key in sub.duplicates())
    return sorted(set(result))


def card_record(*, key: str, card: Node, library: str, path: str, text: str, commit: str, blob_sha: str,
                checked_on: str, settings: Node | None = None, parent_key: str | None = None, parent: Node | None = None,
                settings_path: str | None = None) -> dict[str, Any]:
    nodes = effective_variant(parent, card) if parent is not None else effective_base(card, settings)
    declared_nodes = _node_fields(card)
    name = _string(nodes.get("Name"))
    unresolved = ["CURRENT_GAME_AVAILABILITY_AND_BEHAVIOR_NOT_VERIFIED", "ABILITY_LOGIC_REFERENCE_ONLY"] + _table_issues(card)
    if name is None:
        unresolved.append("Name:MISSING_OR_UNSUPPORTED")
    card_type, type_basis = classify_type(nodes)
    if parent is not None:
        unresolved.append("ALT_ART_INHERITANCE_RECONSTRUCTED_FROM_SNAPSHOT_LOADER")
    asset_id = _numeric(nodes.get("Id"))
    costs = _costs(nodes.get("Cost"), unresolved)
    alternate_costs = _costs(nodes["AlternateCost"], unresolved, "AlternateCost") if "AlternateCost" in nodes else None
    variants = card.get("AltCards") if parent is None else None
    variant_keys = sorted(entry.key for entry in variants.effective_fields() if isinstance(entry.key, str)) if variants is not None and variants.kind == "table" else []
    card_id = stable_card_id(path, key)
    source = {
        "repository": REPOSITORY,
        "commit": commit,
        "path": path,
        "blob_sha": blob_sha,
        "line_start": card.line_start,
        "line_end": card.line_end,
        "definition_sha256": digest_bytes(text[card.start:card.end].encode("utf-8")),
        "url": f"https://github.com/{REPOSITORY}/blob/{commit}/{quote(path, safe='/')}#L{card.line_start}-L{card.line_end}",
        "checked_on": checked_on,
        "authority": "UNOFFICIAL_PLAYTEST_REMAKE_SNAPSHOT",
    }
    mechanics_text = {key: node.value for key, node in sorted(nodes.items()) if key in MECHANICAL_TEXT_FIELDS and node.kind == "literal" and isinstance(node.value, str)}
    references = {key: node.value for key, node in sorted(nodes.items()) if key in REFERENCE_FIELDS and node.kind == "literal" and isinstance(node.value, str)}
    numeric_properties = {key: node.value for key, node in sorted(nodes.items()) if node.kind == "literal" and type(node.value) in (int, float) and key not in ("Id", "Health", "Power")}
    inherited = []
    if parent is not None:
        inherited = sorted(key for key in nodes if not _truthy(declared_nodes.get(key)))
    record = {
        "schema_version": SCHEMA_VERSION,
        "id": card_id,
        "definition_id": card_id + "@" + commit,
        "source_key": key,
        "name": name,
        "aliases": sorted({key} - {name}),
        "library": library,
        "variant_of": stable_card_id(path, parent_key) if parent_key is not None else None,
        "card_type": card_type,
        "type_basis": type_basis,
        "color": _string(nodes.get("Color")),
        "rarity": _string(nodes.get("Rarity")),
        "costs": costs,
        "alternate_costs": alternate_costs,
        "stats": {"health": _numeric(nodes.get("Health")), "power": _numeric(nodes.get("Power"))},
        "artwork_asset_id": asset_id,
        "mechanical_labels": mechanics_text,
        "numeric_properties": numeric_properties,
        "card_references": references,
        "flags": scalar_flags(nodes),
        "flag_provenance": {
            "declared": scalar_flags(declared_nodes),
            "library": scalar_flags(_node_fields(settings)) if settings is not None else {},
            "library_settings_path": settings_path,
            "library_settings_applied_to_this_record": parent is None and settings is not None,
            "inherited_from_parent": inherited,
        },
        "status": classify_status(library, nodes, card, settings, parent),
        "source": source,
        "abilities": ability_metadata(nodes, card, parent, text),
        "alternate_art": {"parent_source_key": parent_key, "variant_keys": variant_keys},
        "unresolved": sorted(set(unresolved)),
    }
    validate_record(record)
    return record


def validate_record(record: dict[str, Any]) -> None:
    """Portable minimum invariants; the JSON Schema documents the full contract."""
    required = {"schema_version", "id", "definition_id", "source_key", "name", "library", "variant_of", "costs", "stats", "status", "source", "abilities", "flags", "unresolved"}
    missing = required - record.keys()
    if missing:
        raise ImportFailure("Missing card fields: " + ", ".join(sorted(missing)))
    if not re.fullmatch(r"card-[0-9a-f]{16}", record["id"]):
        raise ImportFailure("Invalid stable card ID")
    if record["status"]["release"] not in RELEASE_STATUSES or record["status"]["verification"] not in VERIFICATION_STATUSES or record["status"]["scope"] not in SCOPES:
        raise ImportFailure("Invalid status classification")
    if record["source"]["line_start"] > record["source"]["line_end"]:
        raise ImportFailure("Invalid source span")
    if record["library"] == "DWFuture" and record["status"]["release"] != "UNRELEASED_PLAYTEST":
        raise ImportFailure("DWFuture cannot be promoted without independent verification")
    if record["status"]["verification"] != "SOURCE_SNAPSHOT_ONLY":
        raise ImportFailure("This importer cannot assert live verification")


def import_library(*, text: str, path: str, commit: str, blob_sha: str, checked_on: str, settings_text: str | None = None,
                   settings_path: str | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    root, parse_issues = read_module(text)
    if root.duplicates():
        raise ImportFailure(f"Duplicate top-level card keys in {path}: {root.duplicates()}")
    settings, settings_issues = read_module(settings_text) if settings_text is not None else (None, [])
    if settings is not None and settings.duplicates():
        raise ImportFailure(f"Duplicate Settings keys in {settings_path}")
    library = Path(path).stem
    records: list[dict[str, Any]] = []
    top_keys: set[str] = set()
    top_names: set[str] = set()
    alt_count = 0
    if any(isinstance(entry.key, Node) for entry in root.fields()):
        raise ImportFailure(f"Unsupported computed top-level card key in {path}")
    for entry in root.effective_fields():
        if not isinstance(entry.key, str) or entry.value.kind != "table":
            raise ImportFailure(f"Unsupported card entry in {path} at line {entry.value.line_start}")
        key, card = entry.key, entry.value
        top_keys.add(key)
        name = card.scalar("Name")
        if isinstance(name, str):
            top_names.add(name)
        record = card_record(key=key, card=card, library=library, path=path, text=text, commit=commit, blob_sha=blob_sha,
                             checked_on=checked_on, settings=settings, settings_path=settings_path)
        records.append(record)
        variants = card.get("AltCards")
        if variants is None or variants.kind != "table":
            continue
        if variants.duplicates():
            raise ImportFailure(f"Duplicate AltCards keys under {key} in {path}")
        for alternate in variants.effective_fields():
            if not isinstance(alternate.key, str) or alternate.value.kind != "table":
                raise ImportFailure(f"Unsupported AltCards entry under {key} in {path}")
            alt_count += 1
            records.append(card_record(key=alternate.key, card=alternate.value, library=library, path=path, text=text,
                                      commit=commit, blob_sha=blob_sha, checked_on=checked_on, settings=settings,
                                      settings_path=settings_path, parent_key=key, parent=card))
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)):
        raise ImportFailure(f"Stable identity collision in {path}")
    report = {
        "path": path,
        "library": library,
        "blob_sha": blob_sha,
        "top_level_definitions": len(top_keys),
        "top_level_distinct_display_names": len(top_names),
        "nested_alt_definitions": alt_count,
        "imported_records": len(records),
        "status_counts": dict(sorted(Counter(record["status"]["release"] for record in records).items())),
        "scope_counts": dict(sorted(Counter(record["status"]["scope"] for record in records).items())),
        "settings_path": settings_path,
        "settings_scalar_values": {key: node.value for key, node in _node_fields(settings).items() if node.kind == "literal"} if settings is not None else {},
        "parse_issues": parse_issues,
        "settings_parse_issues": settings_issues,
    }
    return sorted(records, key=lambda record: record["id"]), report


def _write_immutable(path: Path, data: bytes) -> None:
    if path.exists():
        if path.read_bytes() == data:
            return
        raise ImportFailure(f"Refusing to overwrite different snapshot data: {path}. Use a new snapshot/output directory and document the migration.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def import_snapshot(*, root: Path = ROOT, source_root: Path | None = None, manifest_path: Path | None = None,
                    output_dir: Path | None = None, checked_on: str | None = None, report_path: Path | None = None) -> dict[str, Any]:
    root = root.resolve()
    source_root = (source_root or root / ".cache/i0mu").resolve()
    manifest_path = manifest_path or root / "sources/manifests/i0mu-tree.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("truncated"):
        raise ImportFailure("Refusing incomplete source tree inventory")
    commit = manifest["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ImportFailure("Source manifest must pin a full commit SHA")
    checked_on = checked_on or manifest["retrieved_on"]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", checked_on):
        raise ImportFailure("checked_on must be YYYY-MM-DD")
    entries = {entry["path"]: entry for entry in manifest["tree"] if entry["type"] == "blob"}
    paths = sorted(path for path in entries if re.fullmatch(r"ReplicatedStorage/CardLibrary/[^/]+\.lua", path))
    if not paths:
        raise ImportFailure("No CardLibrary modules in source manifest")
    output_dir = output_dir or root / ("database/cards/i0mu-" + commit[:7])
    report_path = report_path or root / "sources/manifests/import-report.json"
    all_records: list[dict[str, Any]] = []
    libraries: list[dict[str, Any]] = []
    pending_outputs: dict[Path, bytes] = {}
    verified_inputs: set[str] = set()

    def read_verified(path: str) -> str:
        file = source_root / path
        if not file.is_file():
            raise ImportFailure(f"Missing source input: {path}")
        data = file.read_bytes()
        expected = entries[path]
        if git_blob_sha(data) != expected["sha"]:
            raise ImportFailure(f"Source blob hash mismatch: {path}")
        if "size" in expected and len(data) != expected["size"]:
            raise ImportFailure(f"Source byte count mismatch: {path}")
        verified_inputs.add(path)
        return data.decode("utf-8")

    for path in paths:
        text = read_verified(path)
        settings_path = path[:-4] + "/Settings.lua"
        settings_text = read_verified(settings_path) if settings_path in entries else None
        records, library_report = import_library(text=text, path=path, commit=commit, blob_sha=entries[path]["sha"],
                                                checked_on=checked_on, settings_text=settings_text,
                                                settings_path=settings_path if settings_text is not None else None)
        all_records.extend(records)
        shard = output_dir / (library_slug(library_report["library"]) + ".jsonl")
        if shard in pending_outputs:
            raise ImportFailure("Library slug collision: " + str(shard))
        data = "".join(json_text(record) for record in records).encode("utf-8")
        pending_outputs[shard] = data
        try:
            output_name = str(shard.relative_to(root))
        except ValueError:
            output_name = str(shard)
        library_report.update({"output": output_name, "output_sha256": digest_bytes(data), "output_bytes": len(data)})
        libraries.append(library_report)
    ids = [record["id"] for record in all_records]
    if len(ids) != len(set(ids)):
        raise ImportFailure("Global stable identity collision")
    id_set = set(ids)
    for record in all_records:
        if record["variant_of"] is not None and record["variant_of"] not in id_set:
            raise ImportFailure("Unresolved variant parent")
    base = [record for record in all_records if record["variant_of"] is None]
    aliases = Counter(record["source_key"] for record in all_records)
    report = {
        "schema_version": SCHEMA_VERSION,
        "importer_version": IMPORTER_VERSION,
        "repository": REPOSITORY,
        "commit": commit,
        "checked_on": checked_on,
        "status": "COMPLETE_SOURCE_METADATA_IMPORT",
        "source_integrity": {"algorithm": "GIT_BLOB_SHA1_AND_BYTE_LENGTH", "files_verified": len(verified_inputs)},
        "coverage": {
            "library_files": len(paths),
            "settings_files": len(verified_inputs) - len(paths),
            "top_level_definitions": len(base),
            "unique_top_level_source_keys": len({record["source_key"] for record in base}),
            "distinct_top_level_display_names": len({record["name"] for record in base}),
            "nested_alt_definitions": len(all_records) - len(base),
            "total_source_records": len(all_records),
            "unique_source_keys_including_variants": len(aliases),
            "distinct_display_names_including_variants": len({record["name"] for record in all_records}),
            "runtime_generated_foil_records_imported": 0,
            "current_live_card_count": None,
            "current_live_completeness": "UNKNOWN",
        },
        "status_counts": dict(sorted(Counter(record["status"]["release"] for record in all_records).items())),
        "scope_counts": dict(sorted(Counter(record["status"]["scope"] for record in all_records).items())),
        "duplicate_source_keys_across_libraries": sorted(key for key, count in aliases.items() if count > 1),
        "libraries": libraries,
        "limitations": [
            "Source identities and art variants are not a count of unique collectible gameplay cards.",
            "Library names are source modules, not independently verified expansion names.",
            "Runtime-generated foils, CardLibUpdate changes, and execution-time mutations are excluded.",
            "Current availability, event legality, card text, and behavior require independent verification.",
            "Card descriptions, flavor text, and full effect code are not redistributed; complex logic retains pinned source references.",
            "Ability operation labels are an unordered inventory, not an execution plan or verified rules engine.",
            "Alt art inherits raw parent fields before library Settings in the inspected loader; playtest provenance still conservatively blocks release promotion.",
            "Source code in this unofficial remake may differ from the live game and does not establish runtime authority.",
        ],
    }
    report_data = json_text(report, pretty=True).encode("utf-8")
    # Preflight immutability for every target so a known conflict leaves no
    # partially changed snapshot. Identical reruns are no-ops.
    for path, data in list(pending_outputs.items()) + [(report_path, report_data)]:
        if path.exists() and path.read_bytes() != data:
            raise ImportFailure(f"Refusing to overwrite different snapshot data: {path}. Use a new snapshot/output directory and report path.")
    for path, data in pending_outputs.items():
        _write_immutable(path, data)
    _write_immutable(report_path, report_data)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Knowledge repo root")
    parser.add_argument("--source-root", type=Path, help="Local cached source tree (Lua is never executed)")
    parser.add_argument("--manifest", type=Path, help="Pinned source tree manifest")
    parser.add_argument("--output-dir", type=Path, help="New immutable snapshot directory")
    parser.add_argument("--report", type=Path, help="New immutable report path")
    parser.add_argument("--checked-on", help="Evidence retrieval date YYYY-MM-DD; defaults to manifest")
    args = parser.parse_args()
    try:
        report = import_snapshot(root=args.root, source_root=args.source_root, manifest_path=args.manifest,
                                 output_dir=args.output_dir, checked_on=args.checked_on, report_path=args.report)
    except (ImportFailure, LuaReadError, OSError, ValueError, KeyError) as exc:
        print("Import failed: " + str(exc), file=sys.stderr)
        return 1
    print(json_text({"commit": report["commit"], "coverage": report["coverage"], "status_counts": report["status_counts"]}, pretty=True), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
