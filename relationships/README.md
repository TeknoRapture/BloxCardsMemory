# Reviewed relationships

The initial [Debt graph](graph/debt-seed.json) contains source-derived mechanics and explicitly conditional strategic relationships. Each edge has a direction, relation, conditions, evidence class, and pinned source URL. Card nodes also link the graph node ID to the catalogue's stable `card_id` and immutable `definition_id`.

Use `python3 tools/cards.py graph "The Gunderworld" --depth 2` to inspect incoming and outgoing connections. Traversal retains the original edge direction and qualifiers. A path does not itself prove a legal sequence, infinite loop, winning combo, or effective counter.

The [Debt mechanic backlinks](../wiki/mechanics/debt.md) connect graph cards to their generated pages. [Reviewed mechanics](../mechanics/resources/debt.md) and [the case study](../strategy/balance-analysis/medieval-clash.md) supply the interpretation and its limits.

For new edges, distinguish directly declared source behavior, reproduced live behavior, and strategic inference. Record targets, zone, timing, resource prerequisites, and failure conditions when known. Keep unresolved assumptions visible.
