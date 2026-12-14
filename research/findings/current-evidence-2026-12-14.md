# Medieval Clash: dated community evidence and remaining verification gaps

Checked **December 14, 2026**. This continuation adds newer, revision-pinned community evidence to the [initial investigation](../../strategy/balance-analysis/medieval-clash.md). It does **not** replace the November source snapshot or establish verified live execution.

## What the new evidence changes

The public Blox Cards wiki supplies materially different descriptions for several Debt cards. Advice based only on `DWFuture.lua` can therefore be wrong even before timing questions arise. The strongest examples are Abbey Tyrant and The Phlogiston Plot: their newer wiki descriptions change the mechanism, not just a number.

The [machine-readable research manifest](../../sources/manifests/current-web-evidence-2026-12-14.json) records **21 exact page revisions**, their edit timestamps, page and revision IDs, wikitext hashes, retrieval URLs and links to the canonical [evidence ledger](../../database/evidence/README.md), which holds factual fields, original ability paraphrases and qualifications. Twelve of the fifteen names in the supplied rainbow export have exact wiki text pages. The other three have image-only leads.

These are `COMMUNITY_WIKI` claims. A revision timestamp dates a wiki edit; it does not date an official patch, demonstrate a live rules check, or prove release. Several pages still carry their November or early-December descriptions. No card should become `VERIFIED_CURRENT` solely because this evidence was retrieved today.

## Material differences from the pinned snapshot

| Subject and pinned wiki revision | New community claim | Consequence for research |
| --- | --- | --- |
| [Abbey Tyrant, 129487](https://blox-cards.fandom.com/wiki/Abbey_Tyrant?oldid=129487), edited December 13 | Costs 3R; base Health/Power 800/0. Cast and attack triggers grant a Power increase of 50 per Debt. | The snapshot instead sets Power to 100 times current Debt through an update trigger. These models differ in trigger timing, accumulation and response to repayment. Preserve the disagreement. |
| [The Phlogiston Plot, 129411](https://blox-cards.fandom.com/wiki/The_Phlogiston_Plot?oldid=129411), edited December 11 | Costs 1C 3R. Applies 150 overloaded damage to enemy fighters, prepares itself, then applies 450 overloaded damage when Debt next obliterates its controller's baseplate. | This differs substantially from the snapshot's hand, terrain and baseplate removal package and alternative Neutral cost. The old package must not be presented as the released card's confirmed ability. |
| [Royal Torturer, 129447](https://blox-cards.fandom.com/wiki/Royal_Torturer?oldid=129447), edited December 13 | Costs 1C 3R; base Health/Power 400/650. Its cast trigger gives **4** Debt to each player. | The snapshot uses **3**. A threshold calculation must specify which evidence version it assumes. |
| [High Treason, 129480](https://blox-cards.fandom.com/wiki/High_Treason?oldid=129480), edited December 13 | Costs 3R; inflicts 1300 damage on a selected fighter and adds **13** Debt to its caster. | This agrees with the snapshot's prose but does not independently resolve its operation table's **8** value. Observed execution is still needed. |
| [Margaret Castor the Forgotten, 129207](https://blox-cards.fandom.com/wiki/Margaret_Castor_the_Forgotten?oldid=129207), edited November 30 | Epic rarity, 3R, 400/400; the Debt obliteration event is described as summoning it without an origin-zone restriction. | Snapshot Margaret Castor is Rare and declares baseplate/graveyard trigger eligibility. The title match is only a candidate identity correspondence, and the zone difference remains open. |

The historical side of these comparisons is documented in [Debt mechanics](../../mechanics/resources/debt.md), with exact pinned source spans. This table does not establish that any difference is an official balance change; it establishes that the sources disagree.

[Drakobloxxer Cavalry, revision 129302](https://blox-cards.fandom.com/wiki/Drakobloxxer_Cavalry?oldid=129302), continues to describe a once-per-turn exchange of 600 life for a draw after a baseplate departure, including triggering from the baseplate. This corroborates a description, but does not settle simultaneous departures, its own departure or multiple-copy behavior. [Lowly Squire, revision 129449](https://blox-cards.fandom.com/wiki/Lowly_Squire?oldid=129449), retains the search for a cost containing exactly three Red and adds 10 Debt; it does not say that every other cost component must be zero.

The wiki's [Sacrilege of the Monasteries](https://blox-cards.fandom.com/wiki/Sacrilege_of_the_Monasteries?oldid=129192) describes starter revival, color/group conversion and scaling with prior Debt obliterations. Do not merge it automatically with the snapshot's self-baseplate-removal spell named Sacrilege.

## Coverage of the supplied rainbow deck

The table records **wiki claims**, with Health shown before Power. Costs are preserved as printed. In particular, unexplained `W` notation is not silently changed to another resource.

| Supplied name | Pinned text evidence | Useful content and qualification |
| --- | --- | --- |
| Witch Inquisitor | [129338](https://blox-cards.fandom.com/wiki/Witch_Inquisitor?oldid=129338), December 9 | 3C 1G 1B 1Y; 300/600; Haste; cast-time 300-Power reduction affects **all** fighters until each one's next endstep. |
| Glaecium | [128287](https://blox-cards.fandom.com/wiki/Glaecium?oldid=128287), September 21 | 1C 2G; base 700/0. Conditional damage and Power changes affect itself and a selected fighter. Its printed post-effect stats are not base stats. |
| Studbomb | [129387](https://blox-cards.fandom.com/wiki/Studbomb?oldid=129387), December 10 | Cost printed `2W 1G 1B 1Y`; 400 damage for two same-color target selections; distinctness is unresolved. Meaning of W and target-selection details remain unresolved. |
| Defiled Dogsbody | [129370](https://blox-cards.fandom.com/wiki/Defiled_Dogsbody?oldid=129370), December 9 | 1G 1B 2Y; 500/500. An enemy death during its controller's turn can make a 100/100 copy and then split a selected fighter; frequency and sequence need execution evidence. |
| Aenigma Scholar | [File page](https://blox-cards.fandom.com/wiki/File:Aenigma_Scholar.png), uploaded December 13 | Exact article query returned missing. Artwork supplies a name, not costs, stats or ability text. |
| Herald of Court Susminstre | [129211](https://blox-cards.fandom.com/wiki/Herald_of_Court_Susminstre?oldid=129211), November 30 | 1G; 800/100. Casting or baseplate entry allows a choice among Green, Blue and Yellow. |
| Akitopharan Mortomigrant | [129328](https://blox-cards.fandom.com/wiki/Akitopharan_Mortomigrant?oldid=129328), December 9 | 2C 2G 2B 2Y; 500/500. Describes split, action-search and team-buff options plus corresponding tokens. The choice/token process remains unverified. |
| Pathetic Oddsmaker | [125633](https://blox-cards.fandom.com/wiki/Pathetic_Oddsmaker?oldid=125633), April 26 | 4C; 300/300. Supplies three Crystal-color options. The page warns that original artwork shows an incorrect cost. |
| Urbis, the Holy Isles | [File page](https://blox-cards.fandom.com/wiki/File:Urbis,_the_Holy_Isles.png), uploaded December 11 | Exact article query returned missing. Artwork does not establish rules. |
| Civilised Brute | [129196](https://blox-cards.fandom.com/wiki/Civilised_Brute?oldid=129196), November 29 | 1G 2B 1Y; 900/300. A start-of-own-turn search excludes Blue cards. |
| Pumpkindread Knight | [File page](https://blox-cards.fandom.com/wiki/File:Pumpkindread_Knight.png), uploaded December 11 | Exact article query returned missing. Do not substitute the separate Pumpkindread Perfect page. |
| Imperial Usurer | [129224](https://blox-cards.fandom.com/wiki/Imperial_Usurer?oldid=129224), November 30 | Cost printed `1W 1B 1G`; 400/400; resets its own stats at its controller's endstep. W remains unresolved. |
| Shimmering Stems Sanctify Schisms | [129194](https://blox-cards.fandom.com/wiki/Shimmering_Stems_Sanctify_Schisms?oldid=129194), November 29 | 3G 3B 3Y; 1000/1000; lists Overload, Dextrous and Haste, then attachment and splitting on cast. |
| Robert Haxbury | [129332](https://blox-cards.fandom.com/wiki/Robert_Haxbury?oldid=129332), December 9 | Page calls it Blue but prints `2C 3Y`; 1000/100 and Haste. Its effect gives the opponent a separate Henry token. Preserve the color/cost discrepancy. |
| Frinigus | [125605](https://blox-cards.fandom.com/wiki/Frinigus?oldid=125605), April 25 | 3C; 500/300; cast trigger provides a random Green or Yellow action. April text is not a December live check. |

This coverage enables targeted questions about the supplied deck without inventing its missing rules. It does not demonstrate ownership, event legality, optimal sequencing or an effective counter to the red faction.

## Retrieval and index limitations

Ordinary page retrieval failed for several new pages, while the public MediaWiki API returned their revision data. Each manifest record includes a reproducible revision-ID API URL and the SHA-256 of the returned wikitext. These hashes identify the inspected text, not the live game version.

The category is spelled **Demon Wars Act 2: Mediaeval Clash** on the wiki. Its category-members query returned **42 article pages**, but Witch Inquisitor exists outside that category. Therefore 42 is an index result, not the expansion's card count. Queries for The Gunderworld and Phlogiston Barrel did not yield exact article pages; absence from those queries does not prove removal from the game.

The three image-only rainbow subjects were inspected. Their pictures show named artwork templates with no printed costs, stats or rules. File-upload dates do not establish live availability. The CDN supplied WebP derivatives, so their byte hashes differed from the API's original-file SHA1; the manifest preserves the distinction. No third-party artwork is committed.

## Official and other source checks

The [official Roblox experience description](https://www.roblox.com/games/270748344/Blox-Cards-TCG) still advertises Medieval Clash as Demon Wars' second set. This confirms the announcement already recorded in Phase 1; it does not supply card definitions or exact faction lists.

The [MetaNew event listing](https://newgame.co.jp/metaverse/en/roblox/270748344/blox-cards-tcg/events/) describes support for Green/Blue/Yellow and Mono-Red and names Heretics versus Orthodoxy. It displays December 10 through March 4 alongside a release-date caveat. It is an aggregator, so these dates are recorded as leads, not a verified official schedule. A [Sotwe mirror](https://www.sotwe.com/bloxcards) also attributes a release announcement to the BloxCards account; no original post ID or exact timestamp was established.

An additional [fan catalogue](https://www.bloxcardscatalog.com/) is worth future inventory work. Its indexed homepage reports 3,458 cards, 48 decks and a September 29, 2026 update; its [About page](https://www.bloxcardscatalog.com/about) identifies wiki/community contributions and disclaims official affiliation. Direct access returned HTTP 429, and no current event list or definition was verified from it. These counts describe the indexed site, not game completeness.

## Work still requiring evidence

- The full current red faction export and confirmation that each supplied list is the event's actual fixed deck.
- Official card-level release or patch notes, including exact version dates.
- Current rules for Aenigma Scholar, Urbis and Pumpkindread Knight.
- Resolution of literal cost discrepancies and candidate cross-source identities.
- In-game traces for Debt timing, trigger order, eligible zones and conditional counterplay.

Continue with the [Debt verification queue](../unresolved/debt-questions.md), using the newer claims as explicit competing versions. Keep both the old source record and these community claims available until stronger evidence resolves them.
