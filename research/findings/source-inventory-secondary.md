# Secondary source inventory

Checked **2026-12-14**. This inventory covers the three secondary repositories named in the [approved project prompt](../../PROJECT_PROMPT.md). The primary I0MU snapshot is inventoried separately.

The [machine-readable manifest](../../sources/manifests/secondary-repositories.json) records pinned commits, source paths, blob hashes, archive member hashes, counts, limitations, and the release observation below.

## Findings that affect the initial import

All three repositories are accessible. They serve different purposes and must not be combined into a claim of complete, current card coverage.

| Repository | Inspected default-branch revision | What it supplies | Appropriate use |
| --- | --- | --- | --- |
| [Schrikvis/bloxcards](https://github.com/Schrikvis/bloxcards/tree/e8d74d8c26f1ce79398b879b0043214d13533dc1) | `e8d74d8c26f1ce79398b879b0043214d13533dc1`, committed 2019-07-30 UTC | Historical card definitions, effect documentation, packs, offers, and NPC decks | Historical comparison and parser fixtures obtained locally |
| [BartholomewTwinklenuts/blox-cards-bot](https://github.com/BartholomewTwinklenuts/blox-cards-bot/tree/880f245776e64e8b0ff5376194886b198ceeb170) | `880f245776e64e8b0ff5376194886b198ceeb170`, committed 2026-11-10 UTC | Partial fighter-image collection and a name/image list | Candidate names and visual cross-checks |
| [aliteralshovelshovel/bloxcardsmeta](https://github.com/aliteralshovelshovel/bloxcardsmeta/tree/b9aa4fb269df0e8b7260601bf7d2430cbe5a572a) | `b9aa4fb269df0e8b7260601bf7d2430cbe5a572a`, committed 2026-03-11 UTC | Archived community strategy website with 17 deck pages | Dated strategy hypotheses and deck-list leads |

GitHub's repository `pushed_at` timestamp is not the date of the inspected contents. For example, Schrikvis reports a last push of 2019-10-05, but its inspected default-branch HEAD was committed on 2019-07-30. The meta repository reports a last push of 2026-04-16, but the archived file at HEAD was committed on 2026-03-11. These values are separately preserved in the manifest.

## 1. Historical community library

The [README at the pinned commit](https://github.com/Schrikvis/bloxcards/blob/e8d74d8c26f1ce79398b879b0043214d13533dc1/README.md) describes community maintenance of the card library. It is useful historical evidence; it does not establish current live definitions.

The inspected tree has **33 files**, including nine Lua files under `cardlibrary/`. Seven are candidates containing card definitions or historical variants: `baselibrary.lua`, `BotCards.lua`, `ancientstirrings.lua`, `ancientstirringstemp.lua`, `brown.lua`, `10.12.16.lua`, and `20.11.18.lua`. The other two are test scripts. The base library contains nested alternate-card entries, so counting every named table would overcount gameplay identities. A reconciled unique-card count is not established by this inventory.

[carddocs.md](https://github.com/Schrikvis/bloxcards/blob/e8d74d8c26f1ce79398b879b0043214d13533dc1/carddocs.md) describes the older effect, target, trigger, and modifier vocabulary. Treat these rules as historical until checked against the current engine.

[packs.lua](https://github.com/Schrikvis/bloxcards/blob/e8d74d8c26f1ce79398b879b0043214d13533dc1/packs.lua) supplies 13 named historical pack definitions: Exine, Dominion, Vitality, Thought, Revel, Exotic, Ancient Stirrings, Tribal, Innovative, Teaism's Gifts, Tough Love, Summer Salt, and Easter Feast. Pack names do not automatically identify modern expansions, and their old prices are unsuitable for current acquisition advice.

[offers&codes.lua](https://github.com/Schrikvis/bloxcards/blob/e8d74d8c26f1ce79398b879b0043214d13533dc1/offers%26codes.lua) contains seven preconstructed-deck offers:

- Starter decks: Voidcutter, Immolation, Overgrowth, and Limitless Speed.
- Event decks: Out of Time, Grind to Dust, and Vicious Vanillas.

Nine [AI modules](https://github.com/Schrikvis/bloxcards/tree/e8d74d8c26f1ce79398b879b0043214d13533dc1/AI) contain `bot.Deck` tables: Dragon, Kasodus, MahBucket, Matriarch, Melee Disk, Merchant, Monkey Master, RastaMyPasta, and Scholar. Their paths and hashes are recorded individually. These are historical NPC lists, not evidence of current NPC availability or rewards.

## 2. Fighter image mirror

The bot repository has **1,915 PNG files** and **1,916 nonempty lines** in [Character.txt](https://github.com/BartholomewTwinklenuts/blox-cards-bot/blob/880f245776e64e8b0ff5376194886b198ceeb170/Character.txt). The extra line comes from a separately hardcoded image entry in its generator; it is not an additional parsed fighter.

[build.py](https://github.com/BartholomewTwinklenuts/blox-cards-bot/blob/880f245776e64e8b0ff5376194886b198ceeb170/build.py) reads fighter sections of four wiki color pages. It explicitly skips sections labelled token, legacy, unused, action, terrain, or gear. It also removes some suffixes and merges names without regard to capitalization. Therefore:

- The image count is neither a complete card count nor a reliable count of distinct gameplay identities.
- The text file provides names and image URLs, not machine-readable ability definitions.
- Its 31-line merge log indicates normalization or alternate-art collisions that need review.
- An empty missing-image log means no failures were recorded by that run; it does not prove full game coverage.

This source is an image-building utility, not an available battle engine.

## 3. Archived strategy website

The repository tree contains one [ZIP file at the pinned commit](https://github.com/aliteralshovelshovel/bloxcardsmeta/blob/b9aa4fb269df0e8b7260601bf7d2430cbe5a572a/bloxcardsmeta.zip), sized **10,913,373 bytes**. The GitHub text connector could not read the binary. A pinned raw download was instead read locally, and its Git blob SHA was verified as `b7769175084d2c5d00915abbaa51b6aa37599df1` before inspecting the ZIP. No archived scripts were executed.

The archive contains **84 files**: 20 HTML pages, 59 images, and five CSS/JavaScript files. Seventeen HTML pages discuss decks: Apocryspectres, Blue Gigants, Bioblades, Rainbow Lunar, Rainbow Midrange, Doges, Green Blessings, Green Heroes, Gyro, Lycanthropes, Noobs, Plurral, Red E/L, RG Liberate, RGY Zoo, RY Gears, and RY Midrange. Their member paths, hashes, author credits, and screenshot paths are in the manifest.

The tier-list page labels its update date `3/8/2026`; this raw date string is preserved without imposing a date-format assumption. The commit already predates the December event. Deck lists appear as images, and the 17 pages contain no text deck-export strings. Their strategic rankings are community opinions, not current verified match results.

**Quality issue:** the strategy paragraph in `bloxcardsmeta/tierlist/doges.html` is identical to that in `bloxcardsmeta/tierlist/noobs.html` and discusses Noobs. Do not ingest that paragraph as Doge strategy. This is a verified content mismatch in the pinned archive, not a judgment about the authors' overall expertise.

## 4. Official release observation

On 2026-12-14, the [official Roblox experience page](https://www.roblox.com/games/270748344/Blox-Cards-TCG), published by Chaos Organization, displayed a DWA2 title and advertised Medieval Clash as the second of four Demon Wars sets. This establishes that the official page is advertising the set now.

It does **not** verify every card in the earlier `DWFuture.lua` snapshot, its final stats or effects, an exact release time, or the next balance-patch time. Keep imported playtest definitions marked **UNRELEASED / PLAYTEST relative to their source snapshot** until individual release and current-behavior evidence is attached. A general set announcement must not promote all future-file cards automatically.

No exact imminent-update ETA or complete official card-by-card patch notes were verified in this focused search. That is a research gap, not proof that no such announcement exists.

## 5. Incorporation and next verification work

No license file was found in any of the three inspected repository trees; none was found inside the meta ZIP either. GitHub's license metadata was also empty. This inventory records references, metadata, and derived findings. Redistribution permission for upstream code, card images, and strategy prose remains **not established**.

Next useful steps are to compare historical names with the primary importer without silently merging identities, verify current card text against dated evidence, and obtain current faction-deck exports. The old precon and NPC lists can support historical research, while the archived strategy pages can supply hypotheses to test. None of these secondary sources establishes the full December event decks, proves the red deck unbeatable, or supplies current matchup statistics.
