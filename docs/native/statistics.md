# Game statistics

Statistics appear in several forms: log events, displayed postgame cells, contextual native counters and results derived from outcomes. Similar names across these sources do not establish identical meaning or reset scope.

The [catalog](statistic-catalog.md) / [JSON](../../data/native/statistics.json) contains 40 statistic/result/research entries, 25 known medal award codes/labels and 32 compiled gameplay-stat tag strings. The overlapping research inventory contains 44 gameplay-stat names. These are evidence inventories, not counts of independently verified counters.

## Displayed and logged values

| Statistic | Native source | Units and interpretation |
| --- | --- | --- |
| XP | Postgame `XP` cell | Displayed integer points; not a lifetime career total. |
| Kills | Postgame `Kills` cell | Integer count where the layout exposes it. The inspected Gun Game layout does not. |
| Deaths | Postgame `Deaths` cell | Integer count; not inferred from unnamed health/death log messages. |
| Damage | Postgame `Damage` cell | Displayed integer points. Contextual native damage doubles are a separate representation. |
| Hill Time | Postgame `Hill Time` cell | Integer seconds verified for King of the Hill against a displayed value of 17 seconds. Team outcome points/time and individual hill time are different values. |
| Captures | Postgame `Captures` cell | Observed for Domination, Multi-team Domination and Multi-team Hotzone. Interpret other modes independently. |
| Score | Postgame `Score` cell on some layouts | Mode-specific points. Do not assume equivalence with kills, outcome scores or every native field named Score. |
| Medals | `LogGF1047Medal: Awarding <MD_code> to <name>` | An observed award event with recipient-name evidence. |
| Round results | `SetExperienceOutcome` blocks | Outcome tags, reasons, winner labels and ordered mode-specific scores. These are not named player combat totals. |

Read cells with their unique displayed labels from [scoreboard memory](scoreboards-and-memory.md). Read outcomes and medal records using the exact [log grammar](game-logs.md). A position that means Kills in one mode can mean something else in another.

## Derived results

**Matches played** can be calculated from distinct finished matches and participation evidence. A pregame transition, a joined lobby or repeated reading of the same match is not another completed match. No complete native career match counter is established by this evidence.

**Overall score and winner** depend on the game rules and explicit outcomes. Takedown uses round wins; summing raw round points or taking only the final round's winner is insufficient. The native `TeamID.TeamID` joins a `Team_N` outcome label to team/player rows. Display order, color and highest XP do not identify the winner. FFA outcomes require unambiguous player evidence rather than invented team membership.

**Royale wins** can be derived for a single-outcome Arena Royale match when the Hangman experience, final winner outcome and native roster agree. Observed evidence uses `Experience.Outcome.Winner`, `Experience.OutcomeReason.Takedown.TeamWipe` and a `Team_N` winner. Match N to the actual native team ID, not a grouping ordinal. A known member of that winning team has a win; missing or ambiguous team/outcome evidence leaves the result unknown. Top 3/Top 5 medals are threshold awards and do not prove first place.

## Contextual native counters

The full native stat store includes names associated with **Assists, ShotsFired, Hits, PrecisionHits, Reloads, PortalsFired and PortalsPlaced**. Their reset scopes and detailed gameplay semantics still need controlled verification. Related names include Damage, Deaths, Kills, KillsAndAssists, Score, MedalsAwarded and QuickSwapKills. Native values with these names are not automatically equivalent to final displayed totals.

A native stat key contains both an ID and Context. Several entries with the same tag can describe overlapping scopes. Preserve context dimensions rather than summing blindly. Runtime FName indices are session-specific; absent tags mean unknown rather than zero. See [the native stat stores](experimental-counters.md) for layouts and read methods.

Before deriving totals or accuracy, establish whether a shot means a trigger action, burst or projectile; whether hits include multiple pellets/targets; whether reloads mean started or completed actions; and how failed portal shots, replacements, deaths, weapon switches and round boundaries affect each value.

Compiled Hangman survival definitions and `GameStats.Medal.*` tag strings also exist. Definitions alone do not prove that a readable per-player value exists. Surviving a sequence is not equivalent to winning the match.

## Medals

`MD_*` award codes are an open namespace. The [known-code catalog](statistic-catalog.md#known-medal-award-codes) is not a complete enum or a definition of every award condition. Preserve unfamiliar codes.

Keep each award's native code and recipient evidence. Duplicate names can prevent safe attribution. A displayed label does not establish an exact award rule. `MD_ThroughPortalKill`, the compiled tag `GameStats.Medal.ThroughPortalKill`, a hit through a portal and a time-based estimate of a portal kill are distinct observations.

## Unresolved statistics

- **Portals walked through:** no verified cumulative counter. Last-teleport timestamps and movement teleport indices describe different state.
- **Exact Royale placement, revives and MVP totals:** no general verified final counter. `MVPSelectedPlayerState` is a candidate selection reference with unresolved lifecycle and mode coverage.
- **Accuracy and precision/headshot kills:** shot/hit scopes and units must agree. Precision hits are not precision kills; hit bone names alone are insufficient.
- **Assists from KillsAndAssists minus Kills:** unsafe without matching scope, reset rules and credit semantics. `KillPlusAssistCount` in the UI is a separate field.
- **Teabags, item pickups and complete career/rank/race totals:** a complete native read path is not established here. Historical leaderboard snapshots do not prove current memory availability.

## Interpretation rules

Preserve build, mode, source, raw text, units and uncertainty. Display strings may contain separators or localized formats. Unknown labels, duplicate labels, malformed numbers and missing values must not silently become zero. A displayed integer can differ from a more precise native double.

Distinguish bots using native bot evidence. A final scoreboard can omit departed participants, and game names can be duplicated or truncated. PlayerId and UObject/FName identity are session state, not durable player-account identities.
