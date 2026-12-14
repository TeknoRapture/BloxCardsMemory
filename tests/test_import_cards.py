"""Safety, identity, provenance, and immutable-import contracts."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from tools.import_cards import (
    ImportFailure, ROOT, git_blob_sha, import_library, import_snapshot,
    stable_card_id,
)
from tools.lua_subset import LuaReadError, read_module


COMMIT = "a" * 40
PATH = "ReplicatedStorage/CardLibrary/Fixture.lua"


def load(text: str, *, path: str = PATH, settings: str | None = None):
    return import_library(text=text, path=path, commit=COMMIT,
                          blob_sha=git_blob_sha(text.encode()), checked_on="2026-12-14",
                          settings_text=settings,
                          settings_path=path[:-4] + "/Settings.lua" if settings is not None else None)


CARD = '{ Id=12, Name="Original", Health=400, Power=200, Color="Red", Rarity="Common", Cost={Red=3}, Bio="Never export this prose.", Effect={Description="Never export this description.", Ability={OnSummon={Power={{"Damage",200}}, Target="Single"}}} }'


class LuaReaderTests(unittest.TestCase):
    def test_comments_strings_and_nested_names_do_not_create_cards(self):
        text = '''-- ["Fake"] = { Name = "Fake" }
return {
  --[==[ ignored } { "Name" ]==]
  ["Real"] = {
    Name = "Real { bracket } \\"escaped\\"",
    Bio = [=[
      { fake braces }, ["Pretend"] = { Name = "Pretend" }
    ]=],
    Effect = { Description = "Name = Something", Ability = { Name = "Not a card" } },
  },
}'''
        root, issues = read_module(text)
        self.assertEqual([entry.key for entry in root.fields()], ["Real"])
        self.assertEqual(root.get("Real").scalar("Name"), 'Real { bracket } "escaped"')
        self.assertFalse(issues)
        self.assertEqual(root.line_start, 2)

    def test_positional_and_explicit_keys_remain_distinct(self):
        root, _ = read_module('return { "one", [3]="three", Name="label", "two", ["1"]="string" }')
        self.assertEqual(root.scalar(1), "one")
        self.assertEqual(root.scalar(2), "two")
        self.assertEqual(root.scalar(3), "three")
        self.assertEqual(root.scalar("1"), "string")
        self.assertFalse(root.fields()[0].explicit)
        self.assertTrue(root.fields()[1].explicit)

    def test_lua_escapes_and_numbers(self):
        root, _ = read_module(r'''return { a="a\n\t\097\x62\u{63}", b=-0x10, c=1e3, d=.5, e="x\z   y" }''')
        self.assertEqual(root.scalar("a"), "a\n\tabc")
        self.assertEqual(root.scalar("b"), -16)
        self.assertEqual(root.scalar("c"), 1000)
        self.assertEqual(root.scalar("d"), .5)
        self.assertEqual(root.scalar("e"), "xy")

    def test_computed_expressions_stay_opaque(self):
        root, issues = read_module('return { A=2*3, B="x" .. call(), C=Color3.new(1,2,3), D=7 }')
        self.assertEqual([root.get(key).kind for key in ("A", "B", "C")], ["unknown"] * 3)
        self.assertEqual(root.scalar("D"), 7)
        self.assertEqual(len(issues), 3)

    def test_function_body_not_confused_with_adjacent_fields(self):
        root, issues = read_module('return { A=function(x) if x then return {1,2} end return 0 end, B=7 }')
        self.assertEqual(root.get("A").kind, "unknown")
        self.assertEqual(root.scalar("B"), 7)
        self.assertEqual(len(issues), 1)

    def test_executable_module_and_malformed_literals_fail_closed(self):
        for text in ('os.execute("bad"); return {}', 'local x={}; return x', 'return { A="unterminated }', 'return { A={1,2 }'):
            with self.subTest(text=text), self.assertRaises(LuaReadError):
                read_module(text)


class ImportCardTests(unittest.TestCase):
    def test_metadata_export_excludes_prose_and_full_code(self):
        records, report = load('return { Original=' + CARD + ' }')
        record = records[0]
        text = json.dumps(record)
        self.assertNotIn("Never export", text)
        self.assertNotIn('"Description"', text)
        self.assertEqual(record["abilities"]["operations"], ["Damage"])
        self.assertEqual(record["abilities"]["triggers"], ["OnSummon"])
        self.assertEqual(record["abilities"]["normalization"], "REFERENCE_ONLY")
        self.assertFalse(record["abilities"]["runtime_verified"])
        self.assertEqual(record["status"]["verification"], "SOURCE_SNAPSHOT_ONLY")
        self.assertEqual(record["status"]["release"], "UNKNOWN")
        self.assertEqual(report["top_level_definitions"], 1)

    def test_legacy_scalar_effect_power_is_indexed(self):
        for trigger, operation, increase in (("OnSummon", "Strengthen", 500), ("OnDestroy", "Draw", 1)):
            with self.subTest(operation=operation):
                text = ('return { Legacy={ Id=2, Name="Legacy", Health=100, Power=200, Rarity="Common", '
                        'Color="Red", Cost={Red=1}, Effect={Type="' + trigger + '", Power="' + operation +
                        '", Target="Single", Increase=' + str(increase) + '} } }')
                record = load(text)[0][0]
                self.assertEqual(record["abilities"]["operations"], [operation])
                self.assertEqual(record["abilities"]["legacy_types"], [trigger])

    def test_numeric_and_nested_metadata_power_are_not_operations(self):
        text = '''return { Metadata={ Id=2, Name="Metadata", Health=100, Power=200,
            Rarity="Common", Color="Red", Cost={Red=1},
            Effect={Type="OnSummon", Power=500, Ability={OnSummon={
                Power={{"Draw",1}},
                MetaData={Health="SavedVariable_SavedHealth",Power="Variable"}
            }}}
        } }'''
        operations = load(text)[0][0]["abilities"]["operations"]
        self.assertEqual(operations, ["Draw"])
        self.assertNotIn("Variable", operations)

    def test_stable_ids_ignore_artwork_and_display_name_changes(self):
        a, _ = load('return { Original=' + CARD + ' }')
        b, _ = load('return { Original=' + CARD.replace('Id=12', 'Id=99').replace('Name="Original"', 'Name="Renamed"') + ' }')
        self.assertEqual(a[0]["id"], b[0]["id"])
        self.assertNotEqual(a[0]["source"]["definition_sha256"], b[0]["source"]["definition_sha256"])
        self.assertNotEqual(stable_card_id(PATH, "Original"), stable_card_id(PATH, "Other"))
        self.assertNotEqual(stable_card_id(PATH, "Original"), stable_card_id(PATH + "x", "Original"))

    def test_library_settings_override_declared_false(self):
        text = 'return { Original=' + CARD[:-1] + ', PlayTest=false } }'
        records, _ = load(text, settings='return { PlayTest=true, Rarity="Token" }')
        record = records[0]
        self.assertTrue(record["flags"]["PlayTest"])
        self.assertFalse(record["flag_provenance"]["declared"]["PlayTest"])
        self.assertEqual(record["rarity"], "Token")
        self.assertEqual(record["status"]["release"], "UNRELEASED_PLAYTEST")

    def test_false_setting_does_not_erase_playtest_provenance(self):
        text = 'return { Original=' + CARD[:-1] + ', PlayTest=true } }'
        records, _ = load(text, settings='return { PlayTest=false }')
        self.assertFalse(records[0]["flags"]["PlayTest"])
        self.assertEqual(records[0]["status"]["release"], "UNRELEASED_PLAYTEST")

    def test_dwfuture_guard_applies_even_without_true_flag(self):
        records, _ = load('return { Original=' + CARD + ' }', path="ReplicatedStorage/CardLibrary/DWFuture.lua", settings='return {PlayTest=false}')
        self.assertEqual(records[0]["status"]["release"], "UNRELEASED_PLAYTEST")

    def test_zero_stat_resource_token_is_not_asserted_to_be_an_action(self):
        body = CARD.replace("Health=400", "Health=0").replace("Power=200", "Power=0")
        records, _ = load('return { Resource=' + body + ' }', settings='return {Rarity="Token"}')
        self.assertEqual(records[0]["card_type"], "UNKNOWN")
        self.assertEqual(records[0]["type_basis"], "ZERO_STATS_TOKEN_SUBTYPE_UNRESOLVED")
        self.assertEqual(records[0]["status"]["scope"], "TOKEN")

    def test_alt_art_inherits_raw_parent_before_settings(self):
        body = CARD[:-1] + ', Charge=true, AltCards={ Alternate={ Id=13, Name="Alternate", Charge=false, Effect={ Description="Other prose" } } } }'
        records, report = load('return { Original=' + body + ' }', settings='return {PlayTest=true,Rarity="Token",AltCards=nil}')
        by_key = {record["source_key"]: record for record in records}
        parent, alt = by_key["Original"], by_key["Alternate"]
        self.assertEqual(report["nested_alt_definitions"], 1)
        self.assertEqual(alt["variant_of"], parent["id"])
        self.assertEqual(alt["costs"], {"Red": 3})
        self.assertTrue(alt["flags"]["Charge"])
        self.assertEqual(parent["rarity"], "Token")
        self.assertEqual(alt["rarity"], "Common")
        self.assertFalse(alt["flag_provenance"]["library_settings_applied_to_this_record"])
        self.assertEqual(alt["status"]["release"], "UNRELEASED_PLAYTEST")
        self.assertEqual(alt["abilities"]["operations"], ["Damage"])
        self.assertEqual(len(alt["abilities"]["inherited_source_refs"]), 1)

    def test_alt_ability_override_does_not_recursively_merge_triggers(self):
        body = CARD[:-1] + ', AltCards={ Alternate={Name="Alternate", Effect={Ability={OnDeath={Power={{"Draw",1}}}}}} } }'
        records, _ = load('return { Original=' + body + ' }')
        alt = next(record for record in records if record["variant_of"])
        self.assertEqual(alt["abilities"]["triggers"], ["OnDeath"])
        self.assertEqual(alt["abilities"]["operations"], ["Draw"])

    def test_unknown_numeric_values_remain_unknown_and_never_execute(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "must-not-exist"
            body = CARD.replace("Health=400", "Health=2*3").replace("Red=3", f'''Red=os.execute("touch {marker}")''')
            records, report = load('return { Original=' + body + ' }')
            record = records[0]
            self.assertFalse(marker.exists())
            self.assertIsNone(record["stats"]["health"])
            self.assertEqual(record["costs"], {"Red": None})
            self.assertEqual(record["card_type"], "UNKNOWN")
            self.assertEqual(len(report["parse_issues"]), 2)
            self.assertTrue(any("UNSUPPORTED" in note for note in record["unresolved"]))

    def test_duplicate_source_identity_is_reported_not_silently_merged(self):
        with self.assertRaisesRegex(ImportFailure, "Duplicate top-level"):
            load('return { Original=' + CARD + ', Original=' + CARD + ' }')
        with self.assertRaisesRegex(ImportFailure, "identity collision"):
            load('return { A=' + CARD[:-1] + ',AltCards={Shared={Name="Shared"}}}, B=' + CARD[:-1] + ',AltCards={Shared={Name="Shared"}}} }')

    def test_computed_card_key_is_not_silently_dropped(self):
        with self.assertRaisesRegex(ImportFailure, "computed top-level"):
            load('return { [some_function()]=' + CARD + ' }')

    def test_source_record_has_valid_json_schema(self):
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("Optional jsonschema package is not installed")
        schema = json.loads((ROOT / "database/schemas/card.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        record = load('return { Original=' + CARD + ' }')[0][0]
        Draft202012Validator(schema).validate(record)


class SnapshotTests(unittest.TestCase):
    def fixture(self, root: Path) -> tuple[Path, Path]:
        cache = root / ".cache/i0mu"
        path = cache / PATH
        path.parent.mkdir(parents=True)
        data = ('return { Original=' + CARD + ' }').encode()
        path.write_bytes(data)
        manifest = root / "sources/manifests/i0mu-tree.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"repository": "I0MU/BloxCards", "commit": COMMIT, "retrieved_on": "2026-12-14", "truncated": False,
                                       "tree": [{"path": PATH, "type": "blob", "sha": git_blob_sha(data), "size": len(data)}]}))
        return cache, manifest

    def test_repeat_import_is_deterministic_and_snapshot_is_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            first = import_snapshot(root=root)
            shard = root / first["libraries"][0]["output"]
            original_bytes = shard.read_bytes()
            second = import_snapshot(root=root)
            self.assertEqual(first, second)
            self.assertEqual(original_bytes, shard.read_bytes())
            self.assertIsNone(first["coverage"]["current_live_card_count"])
            shard.write_text('modified\n')
            with self.assertRaisesRegex(ImportFailure, "Refusing to overwrite"):
                import_snapshot(root=root)
            self.assertEqual(shard.read_text(), 'modified\n')

    def test_blob_mismatch_prevents_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache, _ = self.fixture(root)
            (cache / PATH).write_text('return {}')
            with self.assertRaisesRegex(ImportFailure, "hash mismatch"):
                import_snapshot(root=root)
            self.assertFalse((root / "database").exists())

    def test_truncated_inventory_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, path = self.fixture(root)
            manifest = json.loads(path.read_text())
            manifest["truncated"] = True
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ImportFailure, "incomplete source tree"):
                import_snapshot(root=root)


if __name__ == "__main__":
    unittest.main()
