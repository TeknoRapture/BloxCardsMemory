# Reproducible tools

Use Python 3.10 or later from the repository root. Acquisition, parsing, search, graph traversal, deck inspection, and wiki generation use the standard library. Schema validation additionally uses `jsonschema`.

## Acquire and import the pinned snapshot

```bash
python3 tools/fetch_sources.py
python3 tools/import_cards.py
```

The downloader verifies each source file against the pinned Git blob SHA before saving it under ignored `.cache/i0mu/`. It never executes downloaded code. `--include-context` also retrieves the pinned pack, quest, deck, and mechanics files used in the research.

The importer safely reads Lua table literals, including comments, long strings and nested alternate artwork. Library settings and explicit card declarations have separate provenance. Unsupported expressions are reported and never executed. It checks source integrity and refuses to silently overwrite a different immutable snapshot output. To add a new source revision, create a new pinned manifest and snapshot directory.

The output is factual metadata with exact ability references. Trigger/operation indexes are not a fully normalized rules engine. Long effect prose, flavor, artwork and original game code are not republished.

## Look up cards

```bash
python3 tools/cards.py search "Debt"
python3 tools/cards.py search --library DWFuture --color Red --limit 50
python3 tools/cards.py show "Abbey Tyrant"
python3 tools/cards.py search --current
```

Search covers names, keys, aliases, and recorded operation/trigger names; it does not search omitted full card prose. Add `--include-variants` for nested artwork records or `--json` for machine-readable search output. The initial catalogue has no independently verified current definitions, so `--current` correctly returns no matches.

An unqualified name may match multiple source identities. Stable IDs resolve exactly. Use `show --source-keys` only when the input is known to be an internal source key; key/name collisions otherwise remain visible.

## Inspect a supplied deck

```bash
python3 tools/cards.py deck path/to/export.txt --collection collections/Tekno/inventory.json
```

The input is a pipe-delimited export or one card name per line; repeated names count copies. When an export is known to contain internal source keys, add `--source-keys`. Different spellings or aliases resolving to one identity share one demand count. Ambiguous names remain unresolved.

This command does not establish live deck legality and does not update inventory. A missing entry in an incomplete inventory remains unknown. Inventory entries should use `card_id` and an explicit integer `quantity`; a `source_key` must resolve uniquely or include its `library`.

## Follow relationships

```bash
python3 tools/cards.py graph "Abbey Tyrant" --depth 2
```

Traversal follows both incoming and outgoing edges while retaining their direction, conditions and evidence labels. Connected nodes do not automatically establish a combo or a valid counter.

## Generate and validate

```bash
python3 tools/build_wiki.py
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests -v
python3 tools/validate.py
```

Validation checks every card against the schema, immutable shard hashes, stable IDs, playtest status, graph endpoints, variant parents, collection shape, and relative Markdown targets. Unit tests exercise safe parsing, settings inheritance, unsupported code, identity ambiguity, alias counting, and incomplete inventories. Tests use synthetic examples; the committed factual snapshot is also validated as a whole.

Generated card pages and library indexes must be regenerated after changing canonical data. Narrative research pages remain hand-reviewed and source-linked.

## Later evidence and selected quests

```bash
python3 tools/evidence.py search "Witch Inquisitor"
python3 tools/evidence.py show "Abbey Tyrant"
python3 tools/evidence.py compare "Herald of Court Susminstre"
python3 tools/evidence.py validate
python3 tools/cards.py deck decks/event/tekno-rainbow-2026-12-13.txt --collection collections/Tekno/inventory.json
python3 tools/acquisition.py search "Travelling Student"
python3 tools/acquisition.py search "Spicy316"
python3 tools/acquisition.py show CompleteStarterQuests
python3 tools/acquisition.py import --fetch
python3 tools/acquisition.py wiki
```

The [evidence ledger](../database/evidence/README.md) stores dated community documentation and user reports separately from card snapshots. `compare` reports structured metadata differences only; it does not interpret prose, infer unexplained cost notation, or select current rules. Every source link retains its candidate identity basis. Observed execution claims require a timestamp and hashed recording; community claims remain unverified documentation. Evidence validation uses the existing `jsonschema` development dependency.

The [acquisition tool](../database/acquisition/README.md) imports a reviewed selection of 16 quest records from two hash-pinned source files. It keeps prerequisites, raw counters and rewards separate from claims about current availability or NPC battle gates. The importer reads Lua data without executing it. Its generated quest index has its own `wiki` command; `build_wiki.py` generates card and evidence pages.

The full validator now checks evidence records and acquisition data too. A collection's identities are resolved against the catalogue before any complete-inventory omission is treated as zero. Unknown IDs and conflicting selectors fail validation.
