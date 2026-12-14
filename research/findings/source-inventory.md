# Phase 1 source inventory

Checked **2026-12-14**. The initial source corpus covers many parts of Blox Cards, including older expansions, tokens, NPC cards, alternate variants, and playtest material. It is not a verified complete roster of the current live game.

Start with the [import report](../../sources/manifests/import-report.json), [primary source manifest](../../sources/manifests/primary-repository.json), [library and pack metadata](../../database/sets/source-libraries.json), and [secondary source findings](source-inventory-secondary.md). These provide the evidence behind the counts and limitations below.

## Source identity and dates

[I0MU/BloxCards](https://github.com/I0MU/BloxCards) describes itself as a **remake for playtesting**. Its provenance has not been established as an official live-game source release. This repository uses the pinned [commit `66ae8cd9918e49832b5abc569bf9a9c0d27fe529`](https://github.com/I0MU/BloxCards/commit/66ae8cd9918e49832b5abc569bf9a9c0d27fe529), committed **2026-11-11 22:54:11 UTC**, and retrieved on **2026-12-14**. The retrieval date does not make the source current.

The recursive tree has **1,298 entries**, including **916 files**, and was not truncated. No project license was found; redistribution permission for upstream code and artwork remains unestablished. Raw source stays in the ignored cache. Published records contain factual metadata and source references, not a copy of the game or its full card prose.

## What was actually counted

The following numbers come from the deterministic importer, whose [report is canonical](../../sources/manifests/import-report.json):

| Measure | Count | Interpretation |
| --- | ---: | --- |
| Top-level card-library files | 31 | Internal source groupings, not 31 independently verified expansions |
| Library settings files | 13 | Overrides and flags that affect interpretation |
| Top-level source definitions / distinct top-level keys | 4,378 | Includes special-purpose, NPC, token, and test definitions |
| Distinct top-level display names | 3,764 | A name is not a complete gameplay identity |
| Explicit nested `AltCards` definitions | 4,244 | Source-authored artwork/variant records, counted separately |
| Total imported source records | 8,622 | 4,378 top-level records plus 4,244 nested variants |
| Distinct display names including variants | 7,109 | Display-name coverage, not unique playable-card coverage |
| Records marked `UNRELEASED_PLAYTEST` | 549 | Explicit or inherited playtest evidence and conservative test classification |
| Records marked `VERIFIED_CURRENT` | 0 | No source snapshot was silently promoted to live verification |

The importer verified the **44 library/settings blobs** against their pinned Git hashes and sizes and reported **zero parse issues**. The source inventory separately verified the 15 ancillary blobs it cites. These checks establish faithful source acquisition and parsing, not complete live coverage.

[CardLibrary.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/CardLibrary.lua) additionally generates foil variants at runtime. Those computed entries were not executed or included in the literal-record count. Stable source keys, display names, tokens, NPC variants, explicit alternate entries, and runtime-generated foils must remain distinct. The current game's unique playable-card count and the exact number missing here remain **unknown**.

## Expansion and pack coverage

[Packs.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Packs.lua) defines **30 named pack records**, including ordinary libraries, act-specific lists, color-filtered packs, seasonal products, and a hidden Variety Pack entry. These records are historical acquisition leads, not verified current shop offerings.

Only **12 source libraries** have direct module-reference bindings to named packs in that file:

| Internal source library | Named pack bindings in the snapshot |
| --- | --- |
| `BeckonMaster` | Beckoned Masters |
| `DemonWars` | Demon Wars |
| `DoomSpire` | Doomspire |
| `LunarImpact` | Lunar Impact |
| `NecroSyndicates` | Necrosyndicates |
| `PitsWipma` | Pits of the Umberlords |
| `SolarConquest` | Solar Conquest |
| `StirringsRedux` | Ancient Stirrings |
| `StrifeArsenal` | Strife's Arsenal; Strife's Arsenal: Red; Strife's Arsenal: Green; Strife's Arsenal: Blue; Strife's Arsenal: Yellow |
| `TemporalHalo` | Temporal Halo |
| `TycoonSimulator` | Tycoon Simulator |
| `UltimatePower` | Ultimate Power |

The mapping is evidence from the source, not a guess from filenames. For example, `BeckonMaster` maps to **Beckoned Masters**, and `StirringsRedux` maps to **Ancient Stirrings**. The four Strife color packs include filter functions and hidden flags; those functions were not executed. Temporal Halo combines a library reference with explicit card references.

Other pack records name **Demon Wars: The Conquerors**, three Necrosyndicates acts, two Doomspire acts, and seasonal/special packs through explicit card lists. A list-based pack need not correspond to a separate Lua library. Sources such as `CommCards`, `HouseOfHorrors`, and `NPE` also carry display overrides in settings. An override is not proof of current purchase availability or an official expansion identity.

The [structured mapping](../../database/sets/source-libraries.json) retains all 31 library names, all 30 pack records, direct bindings, explicit-list counts, hidden flags, historical price fields, and unresolved mappings. In particular, **`DWFuture` has no direct pack binding in this `Packs.lua`**. It must not be assigned wholesale to Medieval Clash merely from its filename or thematic flag.

The old prices and per-pack quantities also must not be confused with current multipack UI totals. `CardStats.lua` computes catalogue statistics; it does not establish live drop probabilities. `AutoCost.lua` formats cost displays; it does not implement the rules for paying costs.

## Playtest definitions and current-event gaps

`DWFuture.lua` contains **28 top-level definitions and four explicit nested variants**. Its settings enable `PlayTest`, so all **32 imported records remain `UNRELEASED_PLAYTEST` relative to this snapshot**. Some entries may have subsequently shipped or changed; verification must attach to the individual card and version.

The [official set-level observation](source-inventory-secondary.md#4-official-release-observation) confirms that the Roblox experience page advertises Medieval Clash now. That does not verify all future-file definitions, and it does not mean every future-file entry belongs to that one release.

A targeted, case-sensitive scan across the 31 library files found no exact text for several names mentioned in the conversation: **Witch Inquisitor, Studbomb, Defiled Dogsbody, Akitopharan Mortomigrant, Urbis, the Holy Isles, and Civilised Brute**. The two supplied Scholar spellings also had no exact match. Herald of Court Susminstre and Pathetic Oddsmaker did appear. These are reproducible **name probes**, not a complete missing-card list: spelling, aliases, and source identity still require reconciliation. The manifest records the exact queries and results without inventing replacements.

## Decks, acquisition, and quests

[FloorDecks.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/FloorMode/FloorDecks.lua) contains **40 named floor-mode preset decks**, each totaling **40 cards**. Their names, source spans, distinct-entry counts, and quantity totals are in the manifest and [deck-source index](../../decks/README.md). These are not automatically the current shop precons, faction starter decks, or NPC opponents' exact lists.

The primary shop client, [MainOffers.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedFirst/Main%20Nieuw/Shop/MainOffers.lua), includes offer identifiers and requests some contents from a server at runtime. Its `StarterPack` reference does not supply the current starter product's full contents. [Deckhandlers.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ServerScriptService/Handlers/Deckhandlers.lua) explicitly labels its fallback starter construction as a guess: it uses configured starters when supplied, otherwise constructs a selection from `StarterCard` flags. This fallback cannot verify the starter deck Tekno actually received.

The [secondary historical library](source-inventory-secondary.md#1-historical-community-library) separately has **seven old precon offers**—four starter decks and three event decks—and **nine NPC deck tables**. Those are useful archived references, not December 2026 availability claims.

[AllQuests.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/Quest/AllQuests.lua) contains **488 category entries**: 223 Achievements, 48 Story, 13 Seasonals, 156 Metaverse, zero Milestones, 14 Progression, and 34 Hidden entries. The separate `AllTasks.lua` has ten task definitions. Their prerequisites and reward data can seed dated acquisition research. They do not establish present quest locations, UI buttons, task availability, or a complete current beginner-task reward list.

## Mechanics and patch history

The card tables preserve costs, flags, trigger vocabulary, operation names, and detailed source references. These support research into **declared** behavior. They do not yet reconstruct authoritative execution semantics.

The [Debt mechanics investigation](../../mechanics/resources/debt.md#why-this-remake-cannot-validate-the-mechanic) documents a material limitation: the remake server skips unsupported effects, and its supported-operation table omits `Debt` and `ActivateTrigger`. Running this remake cannot validate those mechanics against the live game. The [source-conflict register](../unresolved/debt-questions.md#source-conflicts) also records High Treason's text-versus-data Debt discrepancy and Phlogiston Barrel's inconsistent trigger limit. Preserve conflicts instead of selecting the more convenient value.

[NewPatchNotes.lua](https://github.com/I0MU/BloxCards/blob/66ae8cd9918e49832b5abc569bf9a9c0d27fe529/ReplicatedStorage/NewPatchNotes.lua) contains **31 authored entries but 30 effective table keys**. The August 21, 2026 preparation note and September 6, 2026 follow-up both use key `24`; the later assignment overwrites the earlier value in a normally evaluated Lua table. Both authored entries remain useful historical evidence. Its latest explicit patch date is **October 16, 2026**, despite the source commit being in November. This file is not a current patch feed and contains no verified December event update.

## Next research gates

The foundation can now support targeted retrieval and further verification. The next work should address evidence gaps in this order:

1. Obtain complete, dated current event-deck exports and current text/screenshots for the cards involved in Debt interactions. Keep player collection inventories separate from those exports.
2. Reconcile source keys, display names, and artwork variants, then attach card-level release and current-definition evidence. Leave unresolved set mappings and unobserved ownership unknown.
3. Normalize reviewed ability logic into structured conditions and ordered effects, preserving the source and conflicts. Expand the graph from verified interactions rather than inferred keyword co-occurrence.
4. Verify current acquisition methods and restrictions before recommending packs, purchases, or substitutions. Historical pack data can identify where to look; it cannot establish today's price or availability.
5. Require reproducible rules evidence before simulation. Matchup estimates need a validated rules model and measured games; the present metadata import cannot establish win rates or prove an event deck unbeatable.

See the [project prompt](../../PROJECT_PROMPT.md) for the long-term phases and the [wiki](../../wiki/README.md) for navigation into the imported records.
