# BloxCardsMemory

A persistent, crosslinked Blox Cards research and strategy repository for Tekno and Xavier. The initial foundation is implemented: a pinned source inventory, safe metadata importer, structured card catalogue, generated wiki, lookup tools, and the first reviewed Debt case.

**Every imported definition is source-snapshot evidence. None has been independently verified as a current live-game definition. New and playtesting cards remain marked `UNRELEASED_PLAYTEST` until verified.**

## Start here

| Question | Entry point |
| --- | --- |
| What are we building? | [Approved project prompt](PROJECT_PROMPT.md) and [roadmap](ROADMAP.md) |
| Where is a card? | [Card library indexes](wiki/cards.md) or `python3 tools/cards.py search NAME` |
| Which new cards are in the source? | [DWFuture index](wiki/sets/dwfuture.md), explicitly unreleased/playtest relative to its snapshot |
| How does the Debt package work? | [Reviewed Debt mechanics](mechanics/resources/debt.md), [card backlinks](wiki/mechanics/debt.md), and [Medieval Clash investigation](strategy/balance-analysis/medieval-clash.md) |
| How reliable and complete are the sources? | [Primary inventory](research/findings/source-inventory.md), [secondary inventory](research/findings/source-inventory-secondary.md), and [versioning policy](sources/provenance/versioning.md) |
| What does each player own? | [Collection policy](collections/README.md); both inventories currently have unknown coverage |
| How do I reproduce or check this? | [Tool instructions](tools/README.md), [import report](sources/manifests/import-report.json), and [verification results](research/findings/phase1-verification.md) |
| What should an AI agent read first? | [AGENTS.md](AGENTS.md), then the relevant entries in the [knowledge index](wiki/README.md) |

## What is in the initial catalogue?

The primary snapshot is [I0MU/BloxCards commit 66ae8cd](https://github.com/I0MU/BloxCards/commit/66ae8cd9918e49832b5abc569bf9a9c0d27fe529), committed November 11, 2026. Its repository describes a remake for playtesting. The following counts are reproducible from [the import report](sources/manifests/import-report.json):

| Measure | Count |
| --- | ---: |
| Card-library source files inspected | 31 |
| Library settings files inspected | 13 |
| Top-level source definitions | 4,378 |
| Distinct top-level display names | 3,764 |
| Explicit nested alternate-art definitions | 4,244 |
| Total imported source records | 8,622 |
| Records marked `UNRELEASED_PLAYTEST` | 549 |
| Records with release status `UNKNOWN` | 8,073 |
| Independently verified current definitions | 0 |
| Generated top-level card pages | 4,378 |
| Nonempty source-library wiki indexes | 28 |

These are **source identities and artwork variants**, not a claim that the game has 8,622 distinct playable cards. Tokens, NPC definitions, tests, duplicate displayed names, and runtime-generated variants require separate treatment. The initial import excludes runtime-generated foils.

All 28 top-level definitions and four nested artwork variants in `DWFuture` retain the playtest label. The [official Roblox page](https://www.roblox.com/games/270748344/Blox-Cards-TCG) advertises Medieval Clash, but a set announcement does not confirm the current rules of each development definition.

## What works now?

- A non-executing Lua data reader verifies downloaded bytes against pinned Git hashes and records source identity, stats, costs, flags, variants, and provenance.
- JSON Schema and validation checks protect status labels, immutable snapshots, graph endpoints, parent identities, and wiki links.
- Generated card pages link to source-library indexes, variant records, source definitions, and reviewed mechanics. The Debt mechanic links back to the relevant cards.
- Lookup handles ambiguous internal keys and displayed names. Deck inspection counts repeated aliases together and respects incomplete inventories.
- The initial relationship graph has 23 nodes and 26 conditional, evidence-labelled edges for the Debt package.
- Source research records historical precons, floor-mode decks, acquisition evidence, dated patch notes, and gaps without presenting them as current shop or event data.

The ability inventory records trigger/operation labels and exact source spans and hashes. It is **not a complete semantic model of every card**. Long third-party card prose, artwork, and original game source are not republished; see [reuse decisions](sources/provenance/reuse.md).

## First strategic finding

The source definitions support investigating Tekno's observation: several Red cards turn Debt, its threshold event, or baseplate departures into benefits. Adding Debt is therefore not a generic counter. The case study preserves exact conditions, conflicting text/code values, and specific questions for live verification.

The reference remake's battle server approximates rules and skips unsupported effects, including the Debt operation family. It cannot validate this matchup or supply trustworthy live-game win rates. [Evidence and limitations](mechanics/resources/debt.md#why-this-remake-cannot-validate-the-mechanic).

## Quick commands

```bash
python3 tools/cards.py search "Debt"
python3 tools/cards.py show "Abbey Tyrant"
python3 tools/cards.py graph "The Gunderworld" --depth 2
python3 tools/cards.py search --current
```

The last command returns no records until current definitions have actually been verified. Acquisition/import, collection comparison, wiki generation, and validation commands are documented in [tools/README.md](tools/README.md).

## Next evidence to collect

The highest-priority next work is current card-level verification and complete event deck lists, followed by confirmed player inventories. The [Debt verification queue](research/unresolved/debt-questions.md) identifies exact unresolved interactions. The [roadmap](ROADMAP.md) keeps strategic automation and simulation behind their evidence requirements.
