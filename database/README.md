# Structured records

The initial catalogue contains factual metadata extracted from a pinned source snapshot. It is not a verified current player-card list. Read [versioning](../sources/provenance/versioning.md) before making recommendations.

Each source identity has a stable card ID and a version-specific definition ID. Display names, internal source keys, artwork variants, tokens, and player legality remain distinct. Canonical gameplay identities across sources require later reconciliation.

The card schema supports numeric stats, costs, flags, source provenance, release status, verification status, scope, and references to complex ability logic. The first importer retains operation/trigger names and exact source references; it does not claim to implement or fully normalize those abilities. Long third-party descriptions and executable source remain outside the published catalogue.

Use [the schema](schemas/card.schema.json), [the import report](../sources/manifests/import-report.json), and [the wiki index](../wiki/README.md).
