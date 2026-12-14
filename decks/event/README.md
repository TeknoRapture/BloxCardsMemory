# Preserved Medieval Clash deck evidence

Tekno selected the rainbow faction on December 13, 2026 and supplied an export at **21:09:25 UTC / 4:09:25 p.m. Eastern**. The continuation recovered the complete original text from that conversation, replacing the truncated excerpt available during Phase 1.

- [Exact pipe-delimited export](tekno-rainbow-2026-12-13.txt)
- [Dated evidence, full counted list and card-documentation links](../../wiki/evidence/evidence-tekno-rainbow-export-20261213.md)
- [November-source inspection result](tekno-rainbow-2026-12-13-inspection.json)
- [Conditional matchup research](../../strategy/matchups/medieval-clash-rainbow-working-notes.md)

The supplied list contains **40 cards across 15 names**. It is complete as supplied; its identity as the official unmodified faction precon is not established. No cards were added, substituted, inferred from an earlier deck, or counted as confirmed ownership.

## Two different coverage questions

| Measure | Result |
| --- | --- |
| Exact named inputs with one November-source candidate | 1: Herald of Court Susminstre |
| Inputs with multiple November-source candidates | 3: Frinigus, Glaecium, Pathetic Oddsmaker |
| Inputs absent from the November import | 11 |
| Names with a dated community text page | 12 |
| Names still without usable rules | 3: Aenigma Scholar, Pumpkindread Knight, Urbis, the Holy Isles |
| Slots represented by those three unknown-rule names | 8 of 40 |

Source-name ambiguity includes artwork or NPC definitions and is deliberately retained. A likely base-card interpretation must not silently replace the user's exact name or merge distinct source identities. The evidence ledger supplies later documentation without pretending those missing names existed in the old import.

## Reproduce the inspection

```bash
python3 tools/cards.py deck decks/event/tekno-rainbow-2026-12-13.txt --collection collections/Tekno/inventory.json
```

The saved inspection is output from this command. It does not evaluate current legality, acquisition, ownership or win rates. Both collections retain unknown coverage. No full red-faction export has been recovered or independently verified.
