import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from evidence import compare_claims, evidence_matches, load_evidence, validate_evidence


CARD = "card-" + "a" * 16
DEFINITION = CARD + "@" + "b" * 40


def snapshot():
    return {"id": CARD, "definition_id": DEFINITION, "source_key": "Example", "name": "Example", "aliases": [],
            "stats": {"health": 400, "power": 300}, "costs": {"Red": 3},
            "status": {"release": "UNRELEASED_PLAYTEST", "verification": "SOURCE_SNAPSHOT_ONLY"}}


def claim_record():
    return {
        "schema_version": "1.0.0", "id": "evidence-example-r123", "subject": {"kind": "card", "name": "Example"},
        "source": {"authority": "COMMUNITY_WIKI", "title": "Example", "url": "https://example.org/wiki/Example?oldid=123",
                   "revision": "123", "updated_at": "2026-12-13T21:00:00Z", "observed_at": None,
                   "checked_on": "2026-12-14", "locator": "Card table", "content_sha256": "c" * 64},
        "game_version": None, "verification": "DOCUMENTED_NOT_LIVE_VERIFIED",
        "claims": [{"field": "stats.health", "value": 500, "basis": "DOCUMENT_TEXT", "confidence": "HIGH"}],
        "card_links": [{"card_id": CARD, "definition_id": DEFINITION, "identity_match": "DISPLAY_NAME_CANDIDATE"}],
        "artifacts": [], "supersedes": [], "limitations": ["Community text does not establish live execution."]
    }


def deck_record():
    item = claim_record()
    item["subject"] = {"kind": "deck", "name": "Supplied example deck"}
    item["source"].update(authority="USER_REPORT", url=None, revision=None, updated_at=None,
                          observed_at="2026-12-13T21:09:25Z", content_sha256=None)
    item["verification"] = "USER_REPORTED"
    item["card_links"] = []
    item["claims"] = [
        {"field": "deck.contents", "value": [{"name": "Example", "copies": 2}, {"name": "Other", "copies": 1}],
         "basis": "USER_REPORT", "confidence": "HIGH"},
        {"field": "deck.total_cards", "value": 3, "basis": "DERIVED_COUNT", "confidence": "HIGH"},
        {"field": "deck.distinct_names", "value": 2, "basis": "DERIVED_COUNT", "confidence": "HIGH"},
    ]
    return item


class EvidenceTests(unittest.TestCase):
    def test_dated_documentation_never_mutates_or_promotes_snapshot(self):
        card, item = snapshot(), claim_record()
        before, evidence_before = copy.deepcopy(card), copy.deepcopy(item)
        self.assertEqual([], validate_evidence([item], [card]))
        self.assertEqual("DIFFERS_FROM_SNAPSHOT", compare_claims(item, [card])[0]["result"])
        self.assertEqual(before, card)
        self.assertEqual(evidence_before, item)
        self.assertIsNone(item["source"]["observed_at"])
        self.assertIsNone(item["game_version"])

    def test_unknown_subject_can_remain_outside_imported_catalogue(self):
        item = claim_record()
        item["subject"]["name"] = "Unmatched new card"
        item["card_links"] = []
        self.assertEqual([], validate_evidence([item], [snapshot()]))
        self.assertEqual([item], evidence_matches([item], "Unmatched new card", [snapshot()]))
        self.assertEqual([], compare_claims(item, [snapshot()]))

    def test_exact_source_links_keep_multiple_candidates_visible(self):
        item = claim_record()
        other = snapshot()
        other["id"] = "card-" + "d" * 16
        other["definition_id"] = other["id"] + "@" + "b" * 40
        item["card_links"].append({"card_id": other["id"], "definition_id": other["definition_id"], "identity_match": "DISPLAY_NAME_CANDIDATE"})
        self.assertEqual([], validate_evidence([item], [snapshot(), other]))
        self.assertEqual(2, len(compare_claims(item, [snapshot(), other])))
        self.assertEqual([item], evidence_matches([item], DEFINITION, [snapshot(), other]))

    def test_raw_cost_notation_and_prose_are_not_invented_semantics(self):
        item = claim_record()
        item["claims"] = [{"field": "costs_raw", "value": "1W 1B 1G", "basis": "DOCUMENT_TEXT", "confidence": "HIGH"},
                          {"field": "rules.summary", "value": "Some conditional effect.", "basis": "DOCUMENT_TEXT", "confidence": "MEDIUM"}]
        self.assertTrue(all(row["result"] == "NOT_STRUCTURALLY_COMPARABLE" for row in compare_claims(item, [snapshot()])))

    def test_verified_current_is_not_an_evidence_status(self):
        item = claim_record()
        item["verification"] = "VERIFIED_CURRENT"
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_wiki_cannot_claim_observed_execution(self):
        item = claim_record()
        item["claims"][0]["basis"] = "OBSERVED_EXECUTION"
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_wiki_requires_pinned_revision_and_content_hash(self):
        for key in ("revision", "content_sha256", "updated_at"):
            with self.subTest(key=key):
                item = claim_record()
                item["source"][key] = None
                self.assertTrue(validate_evidence([item], [snapshot()]))
        item = claim_record()
        item["source"]["url"] = "https://example.org/wiki/Example"
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_wiki_revision_must_match_one_exact_query_parameter(self):
        for suffix in ("?oldid=1234", "?notoldid=123", "#oldid=123", "/oldid=123",
                       "?oldid=123&oldid=124", "?oldid=123&oldid=123", "?oldid=&oldid=123"):
            with self.subTest(suffix=suffix):
                item = claim_record()
                item["source"]["url"] = "https://example.org/wiki/Example" + suffix
                self.assertTrue(validate_evidence([item], [snapshot()]))
        item = claim_record()
        item["source"]["url"] += "&action=view#Card"
        self.assertEqual([], validate_evidence([item], [snapshot()]))

    def test_execution_basis_cannot_bypass_observation_requirements(self):
        item = claim_record()
        item["source"]["authority"] = "RECORDED_GAMEPLAY"
        item["claims"][0]["basis"] = "OBSERVED_EXECUTION"
        errors = validate_evidence([item], [snapshot()])
        self.assertTrue(any("timestamp and a hashed artifact" in error for error in errors))
        self.assertTrue(any("observation verification label" in error for error in errors))

    def test_execution_requires_timestamp_artifact_and_observation_label_together(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            replay = root / "observation.json"
            replay.write_text('{"synthetic_observation": true}\n', encoding="utf-8")
            item = claim_record()
            item["source"].update(authority="RECORDED_GAMEPLAY", observed_at="2026-12-13T21:30:00Z")
            item["verification"] = "OBSERVED_SINGLE_GAME"
            item["claims"][0]["basis"] = "OBSERVED_EXECUTION"
            item["artifacts"] = [{"path": replay.name, "sha256": hashlib.sha256(replay.read_bytes()).hexdigest()}]
            self.assertEqual([], validate_evidence([item], [snapshot()], root))
            for missing in ("observed_at", "artifacts", "verification"):
                with self.subTest(missing=missing):
                    incomplete = copy.deepcopy(item)
                    if missing == "observed_at":
                        incomplete["source"][missing] = None
                    elif missing == "artifacts":
                        incomplete[missing] = []
                    else:
                        incomplete[missing] = "DOCUMENTED_NOT_LIVE_VERIFIED"
                    self.assertTrue(validate_evidence([incomplete], [snapshot()], root))

    def test_invalid_comparable_types_are_rejected_before_comparison(self):
        values = [("stats.health", True), ("stats.power", False), ("stats.health", "400"),
                  ("stats.power", float("nan")), ("costs", {"Red": True}), ("costs", "3R"),
                  ("color", 1), ("rarity", []), ("card_type", " ")]
        for field, value in values:
            with self.subTest(field=field, value=value):
                item = claim_record()
                item["claims"][0].update(field=field, value=value)
                self.assertTrue(validate_evidence([item], [snapshot()]))
                with self.assertRaisesRegex(ValueError, "Invalid comparable claim value"):
                    compare_claims(item, [snapshot()])

    def test_null_numeric_values_are_unknown_not_agreement_or_disagreement(self):
        cases = [(None, 400, "UNKNOWN_CLAIM_VALUE"),
                 (500, None, "UNKNOWN_SNAPSHOT_VALUE"),
                 (None, None, "UNKNOWN_BOTH_VALUES")]
        for claimed, stored, expected in cases:
            with self.subTest(claimed=claimed, stored=stored):
                item, card = claim_record(), snapshot()
                item["claims"][0]["value"] = claimed
                card["stats"]["health"] = stored
                self.assertEqual([], validate_evidence([item], [card]))
                self.assertEqual(expected, compare_claims(item, [card])[0]["result"])

    def test_nested_null_costs_leave_full_cost_comparison_unknown(self):
        cases = [({"Red": None}, {"Red": 3}, "UNKNOWN_CLAIM_VALUE"),
                 ({"Red": 3}, {"Red": None}, "UNKNOWN_SNAPSHOT_VALUE"),
                 ({"Red": None}, {"Red": None}, "UNKNOWN_BOTH_VALUES"),
                 ({"Red": None, "Blue": 2}, {"Red": 3, "Blue": 1}, "UNKNOWN_CLAIM_VALUE"),
                 ({"Red": 3}, {"Red": 3}, "AGREES_WITH_SNAPSHOT")]
        for claimed, stored, expected in cases:
            with self.subTest(claimed=claimed, stored=stored):
                item, card = claim_record(), snapshot()
                item["claims"][0].update(field="costs", value=claimed)
                card["costs"] = stored
                self.assertEqual([], validate_evidence([item], [card]))
                self.assertEqual(expected, compare_claims(item, [card])[0]["result"])

    def test_invalid_dates_and_mismatched_identity_are_rejected(self):
        item = claim_record()
        item["source"]["checked_on"] = "2026-02-30"
        self.assertTrue(validate_evidence([item], [snapshot()]))
        item = claim_record()
        item["card_links"][0]["card_id"] = "card-" + "d" * 16
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_duplicate_ids_and_fields_are_rejected(self):
        item = claim_record()
        self.assertTrue(validate_evidence([item, copy.deepcopy(item)], [snapshot()]))
        item["claims"].append(copy.deepcopy(item["claims"][0]))
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_supersession_references_and_cycles(self):
        first, second = claim_record(), claim_record()
        second["id"] = "evidence-example-r124"
        second["supersedes"] = [first["id"]]
        self.assertEqual([], validate_evidence([first, second], [snapshot()]))
        first["supersedes"] = [second["id"]]
        self.assertTrue(validate_evidence([first, second], [snapshot()]))
        first["supersedes"] = ["evidence-missing"]
        self.assertTrue(validate_evidence([first], [snapshot()]))

    def test_report_is_not_ownership_or_rules_verification(self):
        item = claim_record()
        item["source"].update(authority="USER_REPORT", url=None, revision=None, updated_at=None,
                              observed_at="2026-12-13T21:09:25Z", content_sha256=None)
        item["verification"] = "USER_REPORTED"
        item["subject"]["kind"] = "deck"
        item["claims"] = [{"field": "deck.total_cards", "value": 40, "basis": "DERIVED_COUNT", "confidence": "HIGH"}]
        self.assertEqual([], validate_evidence([item], [snapshot()]))
        item["verification"] = "REPRODUCED_OBSERVATION"
        self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_deck_contents_requires_names_and_positive_integer_copies(self):
        invalid = [None, {}, ["Example"], [{"name": "Example"}],
                   [{"name": "", "copies": 1}], [{"name": " ", "copies": 1}],
                   [{"name": 5, "copies": 1}], [{"name": "Example", "copies": True}],
                   [{"name": "Example", "copies": 0}], [{"name": "Example", "copies": -1}],
                   [{"name": "Example", "copies": 1.0}], [{"name": "Example", "copies": "1"}]]
        for contents in invalid:
            with self.subTest(contents=contents):
                item = deck_record()
                item["claims"][0]["value"] = contents
                self.assertTrue(validate_evidence([item], [snapshot()]))

    def test_deck_totals_must_match_contents_without_merging_distinct_spellings(self):
        self.assertEqual([], validate_evidence([deck_record()], [snapshot()]))
        for index, bad_value in ((1, 4), (2, 1), (1, True), (1, 3.0), (2, -1)):
            with self.subTest(index=index, value=bad_value):
                item = deck_record()
                item["claims"][index]["value"] = bad_value
                self.assertTrue(validate_evidence([item], [snapshot()]))
        item = deck_record()
        item["claims"][0]["value"] = [{"name": "Example", "copies": 2}, {"name": "example", "copies": 1}]
        self.assertEqual([], validate_evidence([item], [snapshot()]))

    def test_deck_export_and_structured_counts_agree_without_promoting_ownership(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            export = root / "deck.txt"
            export.write_text("Example|Other|Example\n", encoding="utf-8")
            item = deck_record()
            item["artifacts"] = [{"path": export.name, "sha256": hashlib.sha256(export.read_bytes()).hexdigest()}]
            item["claims"].append({"field": "deck.export_path", "value": export.name, "basis": "USER_REPORT", "confidence": "HIGH"})
            before = copy.deepcopy(item)
            self.assertEqual([], validate_evidence([item], [snapshot()], root))
            self.assertEqual(before, item)
            self.assertEqual("USER_REPORTED", item["verification"])
            # Repeated exact names aggregate; neither spelling nor card identity is inferred.
            item["claims"][0]["value"] = [{"name": "Example", "copies": 1}, {"name": "Example", "copies": 1}, {"name": "Other", "copies": 1}]
            self.assertEqual([], validate_evidence([item], [snapshot()], root))
            item["claims"][0]["value"] = [{"name": "Example", "copies": 1}, {"name": "Other", "copies": 2}]
            self.assertTrue(any("Deck export counts disagree" in error for error in validate_evidence([item], [snapshot()], root)))

    def test_deck_export_requires_declared_verified_artifact_and_contents(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            export = root / "deck.txt"
            export.write_text("Example|Other|Example\n", encoding="utf-8")
            item = deck_record()
            item["claims"].append({"field": "deck.export_path", "value": export.name, "basis": "USER_REPORT", "confidence": "HIGH"})
            self.assertTrue(any("declared, verified hashed artifact" in error for error in validate_evidence([item], [snapshot()], root)))
            item["artifacts"] = [{"path": export.name, "sha256": "0" * 64}]
            self.assertTrue(validate_evidence([item], [snapshot()], root))
            item["artifacts"][0]["sha256"] = hashlib.sha256(export.read_bytes()).hexdigest()
            item["claims"] = [claim for claim in item["claims"] if claim["field"] != "deck.contents"]
            self.assertTrue(any("requires valid deck.contents" in error for error in validate_evidence([item], [snapshot()], root)))

    def test_deck_export_rejects_empty_or_non_utf8_artifacts(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            export = root / "deck.txt"
            for data in (b"", b"\xff"):
                with self.subTest(data=data):
                    export.write_bytes(data)
                    item = deck_record()
                    item["claims"].append({"field": "deck.export_path", "value": export.name, "basis": "USER_REPORT", "confidence": "HIGH"})
                    item["artifacts"] = [{"path": export.name, "sha256": hashlib.sha256(data).hexdigest()}]
                    self.assertTrue(any("Invalid deck export" in error for error in validate_evidence([item], [snapshot()], root)))

    def test_artifacts_require_persistent_paths_and_matching_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "deck.txt").write_text("Example|Example\n")
            item = claim_record()
            item["artifacts"] = [{"path": "deck.txt", "sha256": hashlib.sha256((root / "deck.txt").read_bytes()).hexdigest()}]
            self.assertEqual([], validate_evidence([item], [snapshot()], root))
            (root / "deck.txt").write_text("changed")
            self.assertTrue(validate_evidence([item], [snapshot()], root))
            for path in ("../escape.txt", str(root / "deck.txt"), ".cache/source.txt"):
                item["artifacts"][0]["path"] = path
                self.assertTrue(validate_evidence([item], [snapshot()], root))

    def test_loading_is_deterministic_and_does_not_follow_nested_snapshots(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "z.json").write_text(json.dumps({"id": "z"}))
            (root / "a.json").write_text(json.dumps({"id": "a"}))
            (root / "nested").mkdir()
            (root / "nested/ignored.json").write_text("{}")
            self.assertEqual(["a", "z"], [item["id"] for item in load_evidence(root)])


if __name__ == "__main__":
    unittest.main()
