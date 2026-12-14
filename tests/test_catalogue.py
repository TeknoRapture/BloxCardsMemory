"""Risk-focused checks for identity resolution, inventory uncertainty, and graph edges."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cards import graph_walk, inspect_deck, inventory_quantity, parse_deck, validate_inventory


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

    def test_library_qualified_inventory_keys_have_independent_quantities(self):
        data = [record("card-a", "Shared key"), record("card-b", "Shared key")]
        data[1]["library"] = "AnotherLibrary"
        inventory = {"coverage": "partial", "cards": [
            {"source_key": "Shared key", "library": "Synthetic", "quantity": 1},
            {"source_key": "Shared key", "library": "AnotherLibrary", "quantity": 3},
        ]}
        validate_inventory(inventory)
        result = inspect_deck({"card-a": 2, "card-b": 2}, data, inventory)
        self.assertEqual([row["owned"] for row in result["rows"]], [1, 3])
        self.assertEqual([row["shortfall"] for row in result["rows"]], [1, 0])

    def test_unknown_inventory_ids_fail_before_inferring_missing_copies(self):
        data = [record("card-a", "Example")]
        for coverage in ("partial", "complete"):
            with self.subTest(coverage=coverage), self.assertRaisesRegex(ValueError, "Unknown inventory card_id"):
                inspect_deck({"Example": 2}, data, {"coverage": coverage, "cards": [
                    {"card_id": "card-typo", "quantity": 3},
                ]})

    def test_inventory_alias_conflicts_are_checked_even_outside_the_deck(self):
        data = [record("card-a", "Example"), record("card-b", "Another card")]
        inventory = {"coverage": "complete", "cards": [
            {"card_id": "card-b", "quantity": 1},
            {"source_key": "Another card", "quantity": 3},
        ]}
        with self.assertRaisesRegex(ValueError, "Conflicting inventory quantities"):
            inspect_deck({"Example": 2}, data, inventory)

    def test_equal_inventory_aliases_are_not_added_or_mutated(self):
        data = [record("card-a", "Example")]
        inventory = {"coverage": "partial", "cards": [
            {"card_id": "card-a", "quantity": 2},
            {"source_key": "Example", "library": "Synthetic", "quantity": 2},
        ]}
        before = deepcopy(inventory)
        result = inspect_deck({"Example": 3}, data, inventory)
        self.assertEqual(result["rows"][0]["owned"], 2)
        self.assertEqual(result["rows"][0]["shortfall"], 1)
        self.assertEqual(inventory, before)

    def test_conflicting_inventory_selectors_are_rejected(self):
        data = [record("card-a", "Example"), record("card-b", "Another card")]
        selectors = [
            {"card_id": "card-a", "id": "card-b"},
            {"card_id": "card-a", "source_key": "Another card"},
            {"card_id": "card-a", "library": "AnotherLibrary"},
        ]
        for selector in selectors:
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                inspect_deck({"Example": 1}, data, {"coverage": "partial", "cards": [dict(selector, quantity=2)]})

    def test_consistent_inventory_selectors_disambiguate_a_shared_key(self):
        data = [record("card-a", "Shared key"), record("card-b", "Shared key")]
        data[1]["library"] = "AnotherLibrary"
        inventory = {"coverage": "partial", "cards": [
            {"card_id": "card-a", "id": "card-a", "source_key": "Shared key", "quantity": 2},
        ]}
        self.assertEqual(inspect_deck({"card-a": 1}, data, inventory)["rows"][0]["owned"], 2)

    def test_malformed_inventory_shapes_raise_a_validation_error(self):
        for inventory in (None, [], {"coverage": [], "cards": []}, {"coverage": "partial", "cards": [{"card_id": [], "quantity": 1}]}):
            with self.subTest(inventory=inventory), self.assertRaises(ValueError):
                validate_inventory(inventory)

    def test_standalone_inventory_lookup_requires_catalogue_and_resolves_identity(self):
        data = [record("card-a", "Example")]
        inventory = {"coverage": "complete", "cards": [{"source_key": "Example", "quantity": 2}]}
        self.assertEqual(inventory_quantity(inventory, data[0], data), 2)
        with self.assertRaisesRegex(ValueError, "requires the card catalogue"):
            inventory_quantity(inventory, data[0])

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
