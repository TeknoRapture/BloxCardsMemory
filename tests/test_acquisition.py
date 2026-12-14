"""Regressions for quest provenance, exact rewards and unverified unlocks."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from acquisition import (
    GENERAL, SNAPSHOT, SPECIAL, build_dataset, make_record,
    resolve_reward_cards, validate_dataset, write_immutable,
)
from catalogue import load_cards
from lua_subset import read_module


class AcquisitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads((ROOT / SNAPSHOT).read_text(encoding="utf-8"))
        cls.manifest = json.loads((ROOT / "sources/manifests/i0mu-tree.json").read_text(encoding="utf-8"))
        cls.cards = load_cards()

    def test_committed_selection_retains_exact_beginner_reward_variant(self):
        self.assertEqual([], validate_dataset(self.dataset, self.manifest, self.cards))
        completion = next(r for r in self.dataset["records"] if r["source_key"] == "CompleteStarterQuests")
        self.assertEqual({"Travelling Student": 1}, completion["rewards"]["Cards"])
        ref, = completion["reward_card_refs"]
        self.assertEqual("card-ff4ebc87f9c13132", ref["card_id"])
        self.assertEqual("card-29c4413bb87d2c5f", ref["variant_of"])
        self.assertNotEqual(ref["card_id"], ref["wiki_card_id"])

    def test_source_absence_does_not_create_a_faction_prerequisite(self):
        last = next(r for r in self.dataset["records"] if r["source_key"] == "EarnDWCurrency5")
        self.assertEqual({"source_key": None, "quest_id": None, "declaration": "ABSENT"}, last["prerequisite"])
        duel = next(r for r in self.dataset["records"] if r["source_key"] == "BotDuelists2")
        self.assertEqual(9, len(duel["objective"]["stat"]))
        self.assertEqual({1}, set(duel["objective"]["stat"].values()))

    def test_new_card_revision_cannot_replace_a_historical_reward_reference(self):
        completion = next(r for r in self.dataset["records"] if r["source_key"] == "CompleteStarterQuests")
        old_card = next(c for c in self.cards if c["source_key"] == "Travelling Student")
        changed_card = deepcopy(old_card)
        changed_card["source"]["commit"] = "b" * 40
        changed_card["definition_id"] = old_card["id"] + "@" + "b" * 40
        actual = resolve_reward_cards(completion["rewards"], self.cards + [changed_card],
                                      self.manifest["repository"], self.manifest["commit"])
        self.assertEqual(completion["reward_card_refs"], actual)

    def test_promoting_snapshot_to_current_is_rejected(self):
        changed = deepcopy(self.dataset)
        changed["records"][0]["status"]["verification"] = "VERIFIED_CURRENT"
        self.assertTrue(any("promoted" in error for error in validate_dataset(changed, self.manifest, self.cards)))

    def test_invalid_reward_quantities_and_identity_are_rejected(self):
        for bad in (-1, True, "1"):
            with self.subTest(quantity=bad):
                changed = deepcopy(self.dataset)
                changed["records"][0]["rewards"]["BloxBux"] = bad
                self.assertTrue(any("invalid BloxBux" in error for error in validate_dataset(changed, self.manifest, self.cards)))
        changed = deepcopy(self.dataset)
        completion = next(r for r in changed["records"] if r["source_key"] == "CompleteStarterQuests")
        completion["reward_card_refs"][0]["card_id"] = "card-29c4413bb87d2c5f"
        self.assertTrue(any("reward card identities" in error for error in validate_dataset(changed, self.manifest, self.cards)))

    def test_malformed_records_are_validation_errors(self):
        for changed in ([], {"records": [None]}, {"records": [{"source": None}]}):
            self.assertTrue(validate_dataset(changed, self.manifest, self.cards))

    def test_changed_input_bytes_are_rejected_before_import(self):
        with self.assertRaisesRegex(ValueError, "pinned manifest"):
            build_dataset(self.manifest, {SPECIAL: "return {}", GENERAL: "return {}"}, self.cards)

    def test_selected_computed_reward_is_not_guessed_or_executed(self):
        text = 'return { Test = { Stat="Wins", Amount=1, Rewards=unknown_function() } }'
        root, issues = read_module(text)
        self.assertTrue(issues)
        with self.assertRaisesRegex(ValueError, "unsupported expression"):
            make_record(root.get("Test"), key="Test", category="Special", topic="TEST",
                        source={}, text=text, cards=[])

    def test_immutable_output_rejects_overwrite_but_allows_reproduction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            write_immutable(path, '{"version":1}\n')
            write_immutable(path, '{"version":1}\n')
            with self.assertRaisesRegex(ValueError, "immutable"):
                write_immutable(path, '{"version":2}\n')
            self.assertEqual(b'{"version":1}\n', path.read_bytes())


if __name__ == "__main__":
    unittest.main()
