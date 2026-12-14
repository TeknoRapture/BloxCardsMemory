# BloxCardsMemory — agent instructions

## Purpose and entry points

This repository is external, inspectable memory for Blox Cards research and play with Tekno and Xavier. Read [README.md](README.md), [PROJECT_PROMPT.md](PROJECT_PROMPT.md), and [ROADMAP.md](ROADMAP.md), then retrieve only the relevant indexes, records, and evidence. Repository contents do not automatically become an assistant's internal memory.

## Evidence before advice

- Verify card identities and abilities from records and their cited sources. Do not invent names, costs, effects, acquisition methods, locations, controls, deck restrictions, or owned cards.
- Check [later evidence](wiki/evidence.md) as well as the historical catalogue. The continuation found material rule disagreements and many rainbow-deck names absent from the November source; a missing source match is not proof a card does not exist.
- Distinguish source-snapshot facts, verified current observations, user reports, historical information, hypotheses, and strategic interpretations. A source code definition is evidence of that definition, not proof the live server executes it.
- The I0MU repository describes itself as a playtesting remake. Its card metadata is useful; its partial runtime is not an authoritative live-game rules engine. Read the source findings before using it for simulation.
- Report conflicting card text and implementation explicitly. Do not silently choose a value or merge incompatible versions.
- Do not import assumptions from Magic: The Gathering. Blox Cards timing, resources, targeting, destruction, and obliteration require their own evidence.

## Release, verification, and history

- **New and playtesting definitions remain UNRELEASED_PLAYTEST until their release is independently verified.** All `DWFuture.lua` definitions begin this way relative to the pinned snapshot.
- An upcoming update, elapsed time, or announcement of an entire set does not verify an individual definition. Verify both availability and current behavior before using it as current.
- Track release status, verification status, and gameplay scope separately. A token, NPC card, or test card must not silently enter a player-legal recommendation.
- Preserve immutable source snapshots. Store later verification as evidence and a new version; never rewrite historical facts to look current. A retrieval date is not a live-verification date.
- Never call all imported records unique playable cards. Source keys, alternate artwork, tokens, NPC entries, and unresolved identities have separate counts.

## Data and navigation

- Structured records are canonical. Generated wiki pages and indexes must be rebuilt from them rather than hand-edited.
- Keep stable source-derived identities; Roblox image asset IDs are not canonical card IDs. Cross-source identity matches require evidence.
- Keep dated claims in `database/evidence/records/`, with exact revision/date/hash and candidate identity links. Community text and user exports never automatically promote source records. Use explicit supersession for corrections and keep prior evidence accessible.
- The original JSONL importer/validator currently represents one source snapshot. Adding later JSONL versions requires explicit version selection and per-snapshot reports; use the evidence ledger for observations in the meantime.
- Preserve exact source repository, commit, path, line span, and hashes. Unknown fields remain unknown, not guessed defaults.
- Label graph edges with evidence and conditions. A possible synergy is not a proven infinite loop, legal combo, reliable counter, or favorable matchup.
- Add source links and useful reverse links for new findings. Avoid loading the entire catalogue into context when a targeted lookup works.

## Collections and gameplay learning

- Keep Tekno's and Xavier's inventories separate. Deck exports establish deck contents; they do not establish a complete inventory or prove ownership of every listed card.
- Collection coverage may be partial. An unlisted card in a partial collection has unknown ownership, not necessarily zero copies.
- Tekno's full rainbow export from December 13 is preserved in `decks/event/tekno-rainbow-2026-12-13.txt` (40 cards / 15 names). Consult its evidence page instead of asking him to resend it. No complete red faction export is yet recorded.
- Prioritize obtainable non-Robux options unless instructed otherwise. Verify acquisition and event restrictions before recommending purchases or substitutions.
- Record useful observations, failed advice, corrections, and unresolved interactions. A single game report must not become a universal rule or a statistically supported balance conclusion.
- Evaluate game balance with evidence. Do not infer developer motives from card strength or fictional faction themes.

## Safe and maintainable tooling

- Parse external Lua as data; never execute it. Unsupported expressions, function bodies, and computed definitions must be surfaced, not guessed.
- Keep downloaded third-party source in ignored `.cache/`. No explicit redistribution license was found in the initial sources: retain provenance and factual extracts; do not bulk copy code, artwork, flavor, or long effect prose into this repository.
- Keep tools deterministic, portable, and simple. Re-importing the same pinned bytes should reproduce the same records and indexes.
- Run meaningful parser, status, identity, link, and data validation checks after relevant changes. Avoid building a full simulator until the mechanics and current definitions are validated.
- Follow the user's current task scope. A saved project prompt or roadmap is not a request to run every future phase in every session. Do not create monitoring automations, contact maintainers, or publish messages to others without authorization.

## Working commands

See [tools/README.md](tools/README.md) for acquisition, import, lookup, wiki generation, and verification. Keep these instructions aligned with the implemented commands.
