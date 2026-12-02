# Statistics: sources, meaning and availability

The [complete catalog](statistic-catalog.md) / [JSON](../../data/native/statistics.json) records **40 extraction/derived/research entries**, **25 known medal award codes/labels**, and **32 compiled gameplay-stat tag strings**. It also preserves the union of **44 gameplay-stat names** found in retained research. These overlapping inventories are not counts of independently validated statistics. The catalog preserves missingness and distinguishes raw values from application metrics.

## Current extraction

| Statistic | Native source | Units and availability |
| --- | --- | --- |
| XP | Displayed postgame `XP` cell | Integer points; not proof of lifetime career XP. |
| Kills | Displayed postgame `Kills` cell | Integer count where the layout exposes it. Gun Game's observed layout does not. |
| Deaths | Displayed postgame `Deaths` cell | Integer count; not inferred from unnamed health/death log events. |
| Damage | Displayed postgame `Damage` cell | Displayed integer points; native contextual damage doubles are separate evidence. |
| Hill Time | Displayed postgame `Hill Time` cell | Verified integer seconds for King of the Hill. Team outcome points/time and player hill time are different values. |
| Captures | Displayed postgame `Captures` cell | Current projection supports Domination, Multi-team Domination and Multi-team Hotzone; preserve mode semantics. |
| Score | Displayed `Score` cell on some boards | Raw evidence captured. It is not currently mapped into the native cloud metric projection; do not confuse generic API support for `scoreboard.score` with implemented native extraction. |
| Medal events / per-code totals | `LogGF1047Medal: Awarding <MD_code> to <name>` | Counts of observed award events, with unique per-match attribution only. |
| Round outcomes, team/player outcome scores | `SetExperienceOutcome` blocks | Mode-specific points, winner labels, tags and reasons. Not a replacement for named player combat totals. |

Native read paths and attachment validation are in [SGL's scoreboard reader](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/scoreboard.lua), [upload projection](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsScoreboard.cs) and [log parser](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsLog.cs). The private stats-service projection was also reviewed; its aggregation policy is summarized here without publishing private runtime records.

## Derived results

**Matches played** counts eligible completed participation. Joining a lobby, entering pregame, seeing a log line, or receiving both a log and a scoreboard upload does not independently create multiple matches. Source enrichment replaces earlier contributions under one observation identity.

**Overall scores and winners** require mode-specific aggregation of explicit outcomes. Takedown uses round wins; raw round points and the last-round winner are insufficient. Native `gameTeamId` maps outcome `Team_N` labels to player/team rows. Display order, color, XP rank and an array index cannot establish the winning team. FFA requires an unambiguous player winner rather than an invented team. A missing/conflicting result stays unknown.

**Royale Wins** is derived, not a native `RoyaleWins` field. Current eligibility requires:

1. Explicit Arena Royale/Hangman evidence and one completed final outcome, ordinal 1.
2. `Experience.Outcome.Winner`, reason `Experience.OutcomeReason.Takedown.TeamWipe`, and exactly one well-formed `Team_N` winner.
3. A validated native roster containing that actual winning game team ID.
4. A human row with a known game team ID: winning members receive 1, other known teams receive 0. Rows without IDs or matches lacking sufficient evidence receive no value.

Top 3/Top 5 medals are threshold awards, not proof of first place. An earlier Royale match lacking native team IDs cannot be assigned a winner from scoreboard order.

## Native counters awaiting verification

The full native stat store exposes names associated with **Assists, ShotsFired, Hits, PrecisionHits, Reloads, PortalsFired and PortalsPlaced**. The opt-in pilot reads them locally but has not completed controlled gameplay verification. It remains deferred and excluded from public totals. Related names include Damage, Deaths, Kills, KillsAndAssists, Score, MedalsAwarded and QuickSwapKills; their contextual native values are not automatically equivalent to final displayed totals.

Compiled Hangman survival-stat definitions exist, but surviving a sequence or closing sequence does not establish a Royale win. Compiled `GameStats.Medal.*` tags also exist; they are distinct from `MD_*` award codes. Their full list and evidence levels are in the [catalog](statistic-catalog.md).

See [native maps and contexts](experimental-counters.md) for exact structures. A stat is keyed by both ID and Context. Several entries with the same tag may describe overlapping scopes; never sum them blindly. FName indices are session-specific. Missing tags are unknown, not zero. Verify shot/projectile/pellet semantics, reload completion, portal failure/replacement behavior, friendly/self interactions, deaths, weapon switches and round boundaries before deriving accuracy or totals.

## Medals

Award codes are an open namespace. The catalog includes the known named codes used by the current frontend plus the Takedown team-wipe code, but **is not a complete medal definition table**. Unknown codes should still be retained and displayed with a readable fallback.

Count log award events once, retaining the code and recipient evidence. A code's label does not establish the exact award condition. For example, `MD_ThroughPortalKill`, a compiled `GameStats.Medal.ThroughPortalKill` tag, a weapon hit through a portal and a mod's time-based “portal kill” calculation are separate observations. Do not add them together as independent kills.

## Unavailable or non-native sources

- **Portals walked through:** no verified cumulative stat. Last-teleport timestamps and movement teleport indices do not establish a count; the attempted native hook crashed and remains disabled.
- **Exact Royale placement, revives and general MVP totals:** not verified by current SGL extraction. Upstream references are candidates, not public metrics.
- **Accuracy and precision/headshot-kill totals:** cannot be asserted from unverified counter scopes or bone-name heuristics. Precision hits are not precision kills.
- **Teabags and historical career/rank/race totals:** archive presence is not a live read path. Pre-P2P top-100 CSVs, race snapshots, tournament imports and manual P2P ranked input are external datasets.
- **Assists from KillsAndAssists minus Kills:** unsafe without confirming matching scope, reset rules and kill-credit semantics. The raw UI `KillPlusAssistCount` is diagnostic.

## Aggregation rules

Keep source provenance, mode, build, raw text, parsing status and units. Match columns by a unique native label, not fixed index or a previous mode's layout. The current service parses nonnegative integer display strings with supported comma grouping and a bounded maximum; unfamiliar localization, duplicate labels, fractions and malformed values remain unknown. Missing/inapplicable/conflicted data must not enter totals as zero.

Exclude bots from human totals using validated bot evidence. Preserve duplicate names and departed-player evidence; a final scoreboard is not necessarily the entire match roster. Native names and session IDs do not authenticate Discord identities. Placeholder exclusion, alias linking, admin display-name cleanup, season assignment and leaderboard scope are application policies outside native engine structures.

Do not combine historical screenshots, log outcome scores, native displayed stats and contextual counters merely because they have similar names. Each requires an explicit source-specific mapping and replacement/deduplication policy.
