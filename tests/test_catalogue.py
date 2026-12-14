"""Risk-focused checks for identity resolution, inventory uncertainty, and graph edges."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cards import graph_walk, inspect_deck, parse_deck


def record(id_, key, name=None, aliases=None):
    return {"id": id_, "definition_id": id_ + "@snapshot", "source_key": key,
            "name": name or key, "aliases": aliases or [], "library": "Synthetic",
            "status": {"release": "UNKNOWN", "verification": "SOURCE_SNAPSHOT_ONLY", "scope": "UNKNOWN"},
            "source": {"url": "https://example.invalid/pinned"}, "costs": {"Red": 2}}


class CatalogueTests(unittest.TestCase):
    def test_spelling_and_aliases_share_inventory_demand(self):
        data = [record("card-a", "Example", aliases=["Alternate Name"])]
        inventory = {"coverage": "partial", "cards": [{"card_id": "card-a", "quantity": 1}]}
        result = inspect_deck(parse_deck("Example|example|Alternate Name"), data, inventory)
        self.assertEqual(result["total_cards"], 3)
        self.assertEqual(len(result["rows"]), 1)
        self.assertEqual(result["rows"][0]["shortfall"], 2)
        self.assertEqual(len(result["rows"][0]["inputs"]), 3)

    def test_omission_from_partial_inventory_is_unknown(self):
        result = inspect_deck({"Example": 2}, [record("card-a", "Example")], {"coverage": "partial", "cards": []})
        self.assertIsNone(result["rows"][0]["owned"])
        self.assertIsNone(result["rows"][0]["shortfall"])

    def test_omission_from_complete_inventory_is_zero(self):
        result = inspect_deck({"Example": 2}, [record("card-a", "Example")], {"coverage": "complete", "cards": []})
        self.assertEqual(result["rows"][0]["shortfall"], 2)

    def test_ambiguous_display_name_does_not_pick_a_card(self):
        data = [record("card-a", "FirstKey", "Same name"), record("card-b", "SecondKey", "Same name")]
        result = inspect_deck({"Same name": 1}, data)
        self.assertEqual(result["rows"][0]["resolution"], "ambiguous")
        self.assertNotIn("card_id", result["rows"][0])

    def test_explicit_source_key_resolves_a_display_name_collision(self):
        data = [record("card-a", "FirstKey", "Same name"), record("card-b", "SecondKey", "Same name")]
        self.assertEqual(inspect_deck({"FirstKey": 1}, data)["rows"][0]["card_id"], "card-a")

    def test_source_key_display_name_collision_is_not_silently_chosen(self):
        data = [record("card-a", "Key", "New name"), record("card-b", "Different key", "Key")]
        self.assertEqual(inspect_deck({"Key": 1}, data)["rows"][0]["resolution"], "ambiguous")
        self.assertEqual(inspect_deck({"Key": 1}, data, source_keys=True)["rows"][0]["card_id"], "card-a")

    def test_inventory_source_key_must_have_unique_identity(self):
        data = [record("card-a", "Shared key"), record("card-b", "Shared key")]
        data[1]["library"] = "AnotherLibrary"
        inventory = {"coverage": "partial", "cards": [{"source_key": "Shared key", "quantity": 2}]}
        with self.assertRaises(ValueError):
            inspect_deck({"card-a": 1}, data, inventory)
        inventory["cards"][0]["library"] = "Synthetic"
        self.assertEqual(inspect_deck({"card-a": 1}, data, inventory)["rows"][0]["owned"], 2)

    def test_invalid_inventory_does_not_become_zero_ownership(self):
        for quantity in (-1, "2", True, None):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                inspect_deck({"Example": 1}, [record("card-a", "Example")], {"coverage": "complete", "cards": [{"card_id": "card-a", "quantity": quantity}]})

    def test_graph_walk_preserves_edge_direction_and_qualifications(self):
        graph = {"nodes": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}, {"id": "c", "label": "C"}],
                 "edges": [{"from": "a", "to": "b", "relation": "BENEFITS_FROM_DEBT", "evidence_level": "HYPOTHESIS", "conditions": ["Needs a target"]}, {"from": "b", "to": "c", "relation": "COSTS_LIFE"}]}
        result = graph_walk(graph, "b", 1)
        self.assertEqual(len(result["edges"]), 2)
        self.assertEqual(result["edges"][0]["from"], "a")
        self.assertEqual(result["edges"][0]["evidence_level"], "HYPOTHESIS")
        self.assertEqual(result["edges"][0]["conditions"], ["Needs a target"])


if __name__ == "__main__":
    unittest.main()
