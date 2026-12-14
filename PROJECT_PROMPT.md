# Blox Cards — AI Strategic Knowledge Base

## 1. Mission

Develop a comprehensive, persistent, crosslinked, AI-accessible knowledge base for the Roblox game Blox Cards.

The long-term objective is to develop expert-level knowledge of the game, comparable to that of an experienced competitive player, with the ability to:

- Understand and accurately interpret every card.
- Understand game mechanics, effect resolution and interactions.
- Construct competitive and innovative decks.
- Identify powerful combinations and previously overlooked synergies.
- Develop effective counters to opposing decks.
- Analyze gameplay screenshots and recommend moves.
- Build decks based on a player's actual collection.
- Learn from gameplay experience and previous mistakes.
- Objectively evaluate game balance.
- Eventually simulate battles and statistically evaluate decks.

This repository should function as persistent external memory for AI agents working with the user.

## 2. Initial Research Sources

Investigate the following repositories:

**Primary reference repository:**
https://github.com/I0MU/BloxCards

**Card library:**
https://github.com/I0MU/BloxCards/tree/main/ReplicatedStorage/CardLibrary

**Future and playtesting cards:**
https://github.com/I0MU/BloxCards/blob/main/ReplicatedStorage/CardLibrary/DWFuture.lua

**Historical card library:**
https://github.com/Schrikvis/bloxcards

**Additional reference repositories:**
https://github.com/BartholomewTwinklenuts/blox-cards-bot

https://github.com/aliteralshovelshovel/bloxcardsmeta

Supplement these sources with:

- Official Blox Cards announcements and update notes.
- Blox Cards wiki.
- Publicly accessible community discussions.
- Competitive deck lists.
- Gameplay guides.
- User-provided screenshots and observations.
- In-game card descriptions and deck exports.

Evaluate source reliability, currency, licensing and provenance. Do not assume publicly accessible source code is authorized for redistribution. Preserve references and commit identifiers, and only reproduce source material where permitted.

## 3. Critical Versioning Requirements

The primary reference repository is a November 11, 2026 snapshot and predates the official release of Medieval Clash.

Cards within `DWFuture.lua` must initially be marked as **UNRELEASED / PLAYTEST** relative to that snapshot.

Some of these cards may have subsequently been released or modified. Do not treat their playtesting definitions as current official definitions without verification.

Use the following status classifications:

- VERIFIED_CURRENT
- RELEASED_UNVERIFIED
- UNRELEASED_PLAYTEST
- HISTORICAL
- DEPRECATED
- NPC_EXCLUSIVE
- TEST_ONLY
- UNKNOWN

Preserve historical card definitions and balance changes rather than overwriting them.

Record the source, source version, verification date and confidence level for each card and mechanic.

Never present an unreleased or unverified card definition as confirmed current gameplay behavior.

## 4. Repository Architecture

Establish a hybrid architecture combining a crosslinked wiki, structured database and knowledge graph.

Proposed directory structure:

```text
BloxCards/
├── AGENTS.md
├── README.md
├── ROADMAP.md
├── CHANGELOG.md
├── sources/
│   ├── manifests/
│   ├── references/
│   └── provenance/
├── database/
│   ├── cards/
│   ├── sets/
│   ├── keywords/
│   ├── tokens/
│   └── schemas/
├── wiki/
│   ├── cards/
│   ├── sets/
│   ├── mechanics/
│   ├── archetypes/
│   ├── factions/
│   ├── NPCs/
│   └── quests/
├── mechanics/
│   ├── rules/
│   ├── triggers/
│   ├── resources/
│   └── interactions/
├── relationships/
│   ├── graph/
│   ├── synergies/
│   ├── counters/
│   └── combos/
├── decks/
│   ├── precons/
│   ├── competitive/
│   ├── experimental/
│   ├── event/
│   └── NPC/
├── collections/
│   ├── Tekno/
│   └── Xavier/
├── strategy/
│   ├── fundamentals/
│   ├── archetypes/
│   ├── matchups/
│   ├── counters/
│   └── balance-analysis/
├── battle-journal/
│   ├── matches/
│   ├── discoveries/
│   └── lessons/
├── updates/
│   ├── announcements/
│   ├── balance-patches/
│   └── version-history/
├── research/
│   ├── findings/
│   ├── hypotheses/
│   └── unresolved/
├── tools/
├── simulator/
└── tests/
```

Refine this structure when justified, but retain its fundamental separation of source evidence, structured facts, strategic interpretation and observed gameplay.

## 5. Wiki and Crosslinking

The repository must be extensively crosslinked to facilitate efficient AI navigation and minimize unnecessary context and token consumption.

Every card, mechanic, set, deck and archetype should have a stable identifier.

Card wiki entries should link to:

- Their originating sets.
- Relevant mechanics.
- Keywords and triggers.
- Related tokens.
- Known synergies.
- Known counters.
- Relevant decks.
- Confirmed combinations.
- Historical versions.
- Relevant gameplay observations.
- Supporting source references.

Mechanic pages should provide reverse links to all relevant cards.

Use standard relative Markdown links compatible with GitHub. Generate indexes, backlinks and card pages automatically wherever practical.

Structured data should be the canonical source of card facts. Avoid manually maintaining duplicate information across the database and wiki.

Create compact master indexes that allow an AI agent to quickly locate relevant information without reading the entire repository.

## 6. Structured Card Database

Create a standardized machine-readable schema for all cards.

Capture, where available:

- Internal identifier.
- Display name and aliases.
- Color.
- Rarity.
- Card type and subtypes.
- Expansion and acquisition methods.
- Stud costs.
- Health and power.
- Effect descriptions.
- Ability definitions.
- Trigger conditions.
- Effect targets.
- Effect resolution behavior.
- Keywords.
- Generated tokens.
- Resource interactions.
- Archetype membership.
- Release and verification status.
- Historical versions.
- Source provenance.

Preserve complex ability logic rather than reducing all abilities to plain-text summaries.

Develop safe, deterministic import tools for parsing supported Lua definitions without executing untrusted source code.

Validate imported data against schemas and check for missing fields, duplicate identifiers, unresolved references and inconsistent definitions.

## 7. Knowledge Graph

Develop a machine-readable graph of relationships between cards, mechanics, resources and strategies.

Relationship types should include, but not be limited to:

- GENERATES_RESOURCE
- CONSUMES_RESOURCE
- REDUCES_COST
- GENERATES_DEBT
- REMOVES_DEBT
- BENEFITS_FROM_DEBT
- TRIGGERS_BANKRUPTCY
- BENEFITS_FROM_BANKRUPTCY
- PREVENTS_BANKRUPTCY
- SUMMONS
- RECURS
- COPIES
- SEARCHES_FOR
- STRENGTHENS
- DESTROYS
- OBLITERATES
- LOCKS
- DISABLES
- COUNTERS
- SYNERGIZES_WITH
- ENABLES_COMBO
- BELONGS_TO_ARCHETYPE

Support bidirectional traversal and multi-step relationship discovery.

Distinguish directly verified mechanical relationships from inferred strategic relationships.

Record evidence and confidence for inferred relationships.

The graph should eventually support automated discovery of resource loops, unusual synergies, indirect counters and potentially broken combinations.

## 8. Strategic Intelligence

Develop knowledge of the game beyond individual card definitions.

Research and document:

- Resource curves.
- Stud economy.
- Card advantage.
- Tempo.
- Board control.
- Aggro, control, combo and midrange strategies.
- Deck consistency.
- Color requirements.
- Opening-hand probabilities.
- Threat assessment.
- Effect timing.
- Win conditions.
- Matchup advantages and weaknesses.
- Counterplay.
- Recursive and self-reinforcing combinations.
- Alternative casting costs.
- Resource conversion chains.

Do not assume that mechanics behave identically to Magic: The Gathering or other card games.

Verify Blox Cards-specific behavior.

## 9. Player Collections

Maintain independent collections for Tekno and Xavier.

Support importing deck exports and card inventories.

Deck recommendations should account for:

- Actual card ownership.
- Number of copies owned.
- Available currency.
- Acquisition methods.
- Affordable substitutions.
- Card availability.
- Player preferences.
- Event-specific restrictions.

Prioritize decks obtainable without Robux unless explicitly instructed otherwise.

Do not invent collection contents or assume a player owns a card.

## 10. Persistent Gameplay Learning

Maintain a battle journal that allows future agents to learn from previous gameplay.

Record:

- Decks used.
- Opposing archetypes.
- Relevant game states.
- Decisions made.
- Expected outcomes.
- Actual outcomes.
- Unexpected interactions.
- Mistakes.
- Successful strategies.
- Failed strategies.
- Lessons learned.
- Outstanding questions.

When a previous interpretation is proven incorrect, update the corresponding knowledge entries and document the correction.

Distinguish isolated observations from reproducible mechanics.

The objective is continual improvement, not merely accumulation of information.

## 11. First Strategic Investigation: Medieval Clash

Use the December 2026 Medieval Clash faction event as the first major strategic research case.

Investigate the mono-red and green/blue/yellow faction decks.

Specifically investigate:

- Debt generation.
- Alternative and zero-cost casting.
- Debt-based strengthening.
- Debt repayment.
- Bankruptcy.
- Baseplate destruction.
- Effects that benefit from bankruptcy or baseplate destruction.
- Resource conversion loops.
- Whether imposing additional debt on an opponent can inadvertently benefit them.
- Effective counters available to the opposing faction.
- Differences in deck consistency, resource efficiency and tempo.

Tekno has observed red decks converting multiple apparent disadvantages of Debt into strategic advantages.

Investigate these observations objectively. Determine whether meaningful counterplay exists, whether the deck has overlooked weaknesses, or whether the event is substantially imbalanced.

Do not assume either faction is superior without supporting evidence.

Track upcoming balance patches and distinguish playtesting card definitions from official released definitions.

## 12. Tools and Automation

Eventually develop tools for:

- Card database import and validation.
- Full-text and structured card search.
- Wiki generation.
- Automatic crosslinking.
- Knowledge graph traversal.
- Deck import and export.
- Collection comparison.
- Deck legality validation.
- Resource curve analysis.
- Synergy detection.
- Counter discovery.
- Combo discovery.
- Balance patch comparison.
- Deck recommendation.

Prefer deterministic, testable tools and portable data formats.

Avoid unnecessary infrastructure and external service dependencies.

## 13. Future Battle Simulator

Preserve architectural compatibility with an eventual Blox Cards simulator.

The simulator should ultimately support:

- Legal deck construction.
- Accurate resource generation.
- Card casting.
- Effect resolution.
- Targeting.
- Trigger ordering.
- Combat.
- Tokens.
- Debt and bankruptcy.
- Recursive abilities.
- Seeded randomness.
- Replayable matches.
- Automated deck evaluation.
- Statistical matchup analysis.

Do not prioritize full simulator implementation until the underlying card database and game mechanics have been sufficiently validated.

## 14. AI Agent Operating Instructions

Create a comprehensive `AGENTS.md` containing permanent project instructions.

All future agents must:

1. Consult the repository before answering substantive Blox Cards questions.
2. Verify card abilities rather than relying on conversational recollection.
3. Use current definitions when evaluating current gameplay.
4. Explicitly distinguish facts, observations, hypotheses and historical information.
5. Record useful discoveries and corrections.
6. Maintain crosslinks and structured relationships.
7. Avoid inventing card names, abilities, locations or acquisition methods.
8. Respect player collection and budget constraints.
9. Optimize repository navigation and context consumption.
10. Remain objective when analyzing strategies and game balance.
11. Preserve source attribution and respect licensing restrictions.
12. Never silently convert unverified information into established facts.

## 15. Implementation Roadmap

### Phase 1 — Foundation and Acquisition
Establish the repository architecture, agent instructions, schemas, source inventory and initial card import pipeline.

### Phase 2 — Knowledge Construction
Populate the card database, mechanics documentation, wiki, indexes and knowledge graph.

### Phase 3 — Research and Verification
Identify missing information, outdated definitions, unreleased cards and undocumented mechanics. Use additional research, including Deep Research when beneficial, to close these gaps.

### Phase 4 — Strategic Intelligence
Implement deck analysis, synergy discovery, counter discovery, collection-aware recommendations and persistent gameplay learning.

### Phase 5 — Simulation
Develop and validate a deterministic battle simulator, followed by statistical deck and matchup analysis.

## 16. Initial Assignment

Begin by inspecting the reference repositories and conducting a comprehensive source inventory.

Determine:

- How many unique cards are available.
- Which expansions are represented.
- Which cards are missing or outdated.
- Which definitions are playtesting or unreleased.
- Which game mechanics can be reconstructed from available evidence.
- Which preconstructed decks and NPC decks are documented.
- Which information requires independent verification.
- Which source material may legally be incorporated into this repository.

Establish the repository foundation, document findings, and begin Phase 1 implementation.

Do not merely produce a research report. Build a maintainable knowledge system capable of expanding and improving over time.

The ultimate goal is to develop genuine strategic expertise in Blox Cards and become an increasingly capable gameplay and deck-building partner for Tekno and Xavier.
