# Individual-match statistics

Reviewed **December 10, 2026**, for Windows x64 build **3.1-643074**. This reference describes one match: displayed postgame cells, log events, contextual native counters, round results and final outcome evidence. Career totals, historical leaderboard snapshots, ranked/race datasets and calculated ratios are outside its scope.

The [catalog](statistic-catalog.md) / [JSON](../../data/native/statistics.json) contains **42 match-source/research entries**, **33 known medal codes** and **32 compiled gameplay-stat tag strings**. An overlapping inventory retains **44 named gameplay-stat tags**. Alternative representations of the same statistic are listed separately; these are not counts of independent verified counters. Planned match statistics remain listed even when no working read exists.

## Evidence and read status

Evidence describes what was verified; read status describes whether an example collection path exists. Neither establishes exhaustive mode coverage.

| Read status | Meaning |
| --- | --- |
| `implemented` | A bounded read exists for the documented match scope, subject to its verification limits. |
| `raw_only` | A raw value/event can be captured, but its normalized statistic or safe player attribution is incomplete. |
| `experimental` | A research reader exists; controlled gameplay verification is incomplete. |
| `not_implemented` | No verified match read is implemented. A tag or UI label is not a numeric value. |
| `blocked` | An attempted method failed stability/verification checks and is disabled. |

`controlled_verification` records counted gameplay actions matching native values. `observed_native_value` establishes a readable value without independently counting each event. `observed_native_name` and `definition_only` establish names, not usable match counts. These distinctions appear separately in the generated catalog.

## Displayed and logged values

| Statistic | Native source | Read status and interpretation |
| --- | --- | --- |
| XP | Postgame `XP` cell | Implemented; displayed integer points. |
| Kills | Postgame `Kills` cell | Implemented where present. Gun Game can omit the column or show an unreliable final value; a verified native fallback for the omitted-column Gun Game layout is described below. |
| Deaths | Postgame `Deaths` cell | Implemented; not inferred from unnamed health-component events. |
| Damage | Postgame `Damage` cell | Implemented; displayed integer points. Native-store damage is a separate representation. |
| Hill Time | Postgame `Hill Time` cell | Implemented for observed King of the Hill layouts; seconds confirmed against a 17-second trial. Team scores and individual hill time are different values. |
| Captures | Postgame `Captures` cell | Implemented for observed Domination, Multi-team Domination and Multi-team Hotzone layouts. Splitball semantics remain unverified. |
| Score | Postgame `Score` cell on some layouts | Raw-only; mode-specific points. Do not equate it with kills, outcome scores or every field named Score. |
| Medal awards | `LogGF1047Medal: Awarding <MD_code> to <name>` | Implemented; retain native code, recipient evidence and source position. |
| Round results | `SetExperienceOutcome` blocks | Implemented; outcome tags, reasons, winner labels and ordered mode-specific scores. |
| Logged health/death events | Health-component messages | Raw-only diagnostic occurrences, without verified general killer/victim attribution. |

Read cells with their unique displayed labels from [scoreboard memory](scoreboards-and-memory.md). Read outcomes and medals using the exact [log grammar](game-logs.md). Column position alone does not identify a statistic.

## Contextual native counters

The host's full native stat store has an implemented read path for **Assists, ShotsFired, Hits, PrecisionHits, Reloads, PortalsFired and PortalsPlaced**. Initial gameplay verification took place on **December 2, 2026**. See the [pinned verification record](https://github.com/SGLifers/SGL/blob/d7f55d7b3fdbd270a8542a202d4c74c3d4f09e1f/docs/native-counter-pilot.md) and [read implementation](https://github.com/SGLifers/SGL/blob/d7f55d7b3fdbd270a8542a202d4c74c3d4f09e1f/src/SGL.Core/StatisticsNativeCounters.cs).

| Native suffix under `GameStats.Player.` | Verified evidence | Remaining limits |
| --- | --- | --- |
| `Assists` | Positive final-postgame bot entries observed | Individual assist events were not independently counted; not a controlled human-assist trial. |
| `ShotsFired` | Cadence trials matched 10 shots, then 5 in a fresh match | Trigger/burst/projectile/pellet conventions for other weapons remain unverified. |
| `Hits` | Five hits matched three body hits plus two head hits | Includes precision hits in this trial; multi-pellet and friendly/self/object behavior not established. |
| `PrecisionHits` | Two native precision hits matched two Cadence head hits | Precision hits are not headshot kills. |
| `Reloads` | One completed Cadence reload matched each trial | Started, canceled, partial and automatic-refill behavior not established. |
| `PortalsFired` | Two portal shots matched two successful placements | Failed shots and replacements not independently tested. |
| `PortalsPlaced` | Two successful placements matched the native count | Replacement and automatically created portal behavior not established. |

A fresh match in the same game process returned five shots after the preceding ten-shot match. This supports a match reset in that scenario; it does not establish every death/life/round reset. Initial verification is complete for these scenarios, not all weapons and modes.

### Read conditions and contexts

Read once at authoritative final postgame from current-world player states. A client can have an empty full store. Validate the executable profile, object ownership, reflected anchors, sparse allocation flags, finite integral counts and stable before/after reads. See [native stat stores](experimental-counters.md) for layouts and bounds.

Each native key includes an ID and Context. Resolve existing names without creating them. Known dimensions are **team, optional platform, game mode, variant category, map, map category, weapon, faction**, and an additional **biome** dimension in Arena Royale. Weapon contexts identify loadout or dependent-loadout items. Preserve distinct weapon entries and require compatible non-weapon dimensions before match-level interpretation. Repeated stat/weapon keys or incompatible dimensions remain unresolved.

Arena Royale biome contexts have been read in saved captures, and updated interpretation has offline saved-capture checks. A fresh automatic end-to-end match validation of that interpretation is pending. Dropping biome or treating its presence as corrupted data can lose readable counters; merging different biomes is also unsafe. This is separate from resolving the arena's displayed name.

Runtime FName indices and fingerprints of those indices are session-specific. Missing entries are unknown, not zero; an explicit verified zero is zero. Retain readable dimension names rather than treating a runtime hash as a persistent match identity.

## Per-match results

**Final score, winner and draw** depend on game rules and explicit outcomes. Takedown uses round wins; summing raw round points or taking only the last round's winner is insufficient. Native `TeamID.TeamID` joins a `Team_N` outcome label to team/player rows. Display order, color and highest XP do not identify the winner. FFA outcomes require unambiguous player evidence rather than invented team membership.

For Arena Royale, observed final evidence uses `Experience.Outcome.Winner`, `Experience.OutcomeReason.Takedown.TeamWipe` and a `Team_N` winner within the Hangman experience. Match N to the actual captured game team ID. Missing or ambiguous roster/outcome evidence leaves that match's result unknown. Top 3/Top 5 award events do not prove first place or supply exact placement.

This reference documents individual-match facts; it does not inventory lifetime wins, matches played, win rates or downstream aggregates.

## Gun Game native kills

On **December 10, 2026**, a fresh authoritative Gun Game match on Abyss (`PortalWarsGameVariant:GV_GunGame_FFA_Default`) verified `GameStats.Player.Kills`: the player reported **25 kills**, and 25 separate weapon contexts each contained one kill. All entries shared the same team, platform, game mode, variant category, map, map category and faction. Only the weapon dimension differed. The final displayed layout contained XP, Damage and Deaths, without Kills.

Read the full native stat map with the same build, world, player identity, reflected layout, sparse-allocation, bounds and stable-read checks used for the seven counters above. Resolve only existing names. Require `VariantCategory.Arena.GunGame` and `MapCategory.Arena`; reject duplicate stat/weapon entries or mismatched nonweapon dimensions. Sum disjoint weapon entries only after those checks. Missing entries are unknown, not zero. This trial does not establish a fallback for other variants, overlapping contexts, round/life resets or a displayed zero. No native hook or memory write was needed. See the [pinned read and verification record](https://github.com/SGLifers/SGL/blob/bf03f86/docs/native-statistics.md).

## Headshot kills, MVP awards and teabags

Reviewed **December 13, 2026** on the same pinned Windows build. These tags use the host's full native stat store and the same bounded, stable final-postgame read conditions as the seven counters above.

| Native tag | Scope | Evidence and limits |
| --- | --- | --- |
| `GameStats.Medal.PrecisionKill` | Player/match with weapon context | Five positive bot entries observed in hosted Team Deathmatch on Abyss. Individual headshot kills were not independently counted. This is separate from precision hits. |
| `GameStats.Player.MVP.Match` | Player/match, no weapon | One positive entry agreed with the current game state's selected MVP. |
| `GameStats.Player.MVP.Team` | Player/match, no weapon | One positive entry per team in that trial. |
| `GameStats.Player.BestOnTeam` | Player/match, no weapon | Recipients agreed with team MVP in that trial; equivalence across modes is not established. |
| `GameStats.Player.Teabags` | Candidate player/match, no weapon | Existing runtime name verified; optional bounded reader implemented. Positive gameplay count remains unverified. |

`/Script/GameFramework1047.GF1047ScoreMVPComponent.MVPSelectedPlayerState` is a weak object reference at offset 256 in the inspected build. Require the component's owner to be the current authoritative game state, then resolve and validate the weak player-state reference against the current roster. That selection agreed with the positive `MVP.Match` entry in the observed trial; highest XP alone is not MVP evidence.

`/Script/GameFramework1047.GF1047Character:ServerRegisterTeabags` takes a `TeabaggedPlayerStates` array. The character also has a reflected `TeabagDistance` float at offset 2604. These establish related native structures, not independently verified teabag-count rules. Teabag Confirmed objective captures are a different statistic.

Weapon headshot entries may be summed only across disjoint weapons with identical nonweapon dimensions. MVP/best-on-team/teabag entries require a single context without weapon scope. Reject duplicate entries and incompatible team, mode, map, faction, platform or biome dimensions. Explicit MVP-type awards are bounded to zero or one; absent entries remain unknown, including nonrecipients. Broader mode and round-reset behavior remains unverified. No new hook or active-match polling is required. See the [read and verification record](https://github.com/SGLifers/SGL/blob/286fc8d/docs/missing-match-stats.md).

Native `GameStats.Player.Wins` and `GameStats.Medal.Match.Win` returned positive values for both teams in a forced-draw diagnostic. They are not a verified alternative to explicit match outcomes.

## Quick-swap, portal-suicide and per-weapon kills

`GameStats.Player.QuickSwapKills` and `GameStats.Medal.PortalSuicideKill` were resolved as existing runtime names on December 13, 2026. Bounded optional readers are implemented, but positive gameplay counts for these two tags remain unverified. Portal-suicide kills mean sending an enemy through a portal to their death; `ThroughPortalKill` and `PortalFlankKill` are separate events.

Accept a single match scope, or sum disjoint weapon contexts only when every nonweapon dimension agrees. Reject duplicate weapons, mixed aggregate/weapon scopes, invalid identifiers and incompatible dimensions. Missing values remain unknown. This uses the same final-postgame read path without new hooks or active-match polling.

Native `GameStats.Player.Kills` weapon entries can be preserved in any validated mode context. A saved Classic Team Deathmatch capture contained five positive weapon-kill rows compatible with the displayed results. Its displayed Kills cell represented `KillPlusAssistCount`: two rows had one more displayed elimination than pure native kills, agreeing with their native assists. Reconcile a weapon breakdown against displayed kills or native kills plus explicit native assists; omit incompatible breakdowns rather than distributing a residual or inventing weapon zeros. Other modes and multi-round lifecycles need independent gameplay checks. This does not establish a general whole-player fallback when a Kills column is absent. See the [read and verification record](https://github.com/SGLifers/SGL/blob/740c4bc/docs/portal-and-weapon-stats.md).

## Medals

The catalog retains **32 observed award codes** plus **Defender**, a recognized label/code not observed in the reviewed match-award inventory. It includes group captures, portal-suicide kills, killstreaks through 30 and multikills through 8. This is an observed inventory, not a complete enum.

Preserve unfamiliar `MD_*` codes. Count each event once by source position and attribute its recipient only when match-local name evidence is unique. Labels do not establish complete award conditions. A `GameStats.Medal.*` gameplay-stat tag is a different representation from a log award code.

Hazard Kill does not establish a general storm-kill counter. A Takedown Team Wipe award does not establish an Arena Royale team-wipe count. Killstreak awards do not establish distinct streak sequences. Top 3/Top 5 awards do not supply a complete placement field.

## Planned and incomplete match statistics

| Statistic/source | Current status | Work still required |
| --- | --- | --- |
| Native `GameStats.Player.Kills` fallback | Implemented; controlled Gun Game verification | One hosted Abyss trial matched 25 kills across 25 weapon contexts. Other variants, round/life reset behavior and unreliable displayed values need separate verification. No in-progress preservation is established. |
| Native Damage, Deaths, KillsAndAssists, Score, MedalsAwarded | Names/values identified; no verified alternative final-match read | Establish context, reset behavior and equivalence independently. Existing scoreboard/log sources remain usable. |
| Quick-swap kills | Experimental bounded reader; runtime name verified | Verify positive `GameStats.Player.QuickSwapKills` counts and quick-swap timing semantics. |
| Portals entered/walked through | Blocked | Passive tests were inconclusive; the native teleport hook crashed twice and remains disabled. |
| Headshot kills | Implemented; positive native values observed | Independent counted kills, broader modes and round resets remain unverified. Do not substitute precision hits. |
| Portal kills (portal-suicide) | Experimental bounded reader; runtime name verified | Verify positive `GameStats.Medal.PortalSuicideKill` counts. Keep flank and through-portal kills separate. |
| Match/team MVP and best on team | Implemented; positive native values observed | Match MVP agreed with the selected-player component. Other modes and round lifecycle remain unverified. |
| Teabags | Experimental bounded reader; runtime name verified | Verify a positive numeric gameplay count and count/reset semantics. |
| Revives, chests looted, item pickups | Not implemented | Establish exact native fields and match-scoped counts. |
| Exact Royale placement | Not implemented | Find explicit finishing-position evidence; do not infer it from row/XP order or threshold medals. |
| Royale survival sequences | Four definitions only; not implemented | Verify player/team and closing-sequence variants of `Hangman*SequencesSurvived`. |
| Standalone Royale team wipes and kills in storm | Not implemented | Establish raw-counter semantics independently of similarly named awards. |
| Distinct killstreak sequences | Not implemented | Distinguish a streak sequence from successive medal thresholds. |
| Active gameplay duration | Not implemented | Separate active play from transitions inside experience boundaries. |
| Other definition-only medal statistics | No native numeric read | Assist Kill, Capture Point Kill/Wipe, Last Standing Kill, One-Hit Kill and Top Score Kill remain definition evidence. Separately collected log awards do not prove native representation equivalence. |

## Interpretation rules

Preserve build, mode, phase, authority, source, raw text, units and uncertainty. Unknown labels, duplicate labels, malformed numbers and missing values must not become zero. A displayed integer can differ from a native double.

Use native bot evidence. A final scoreboard can omit departed participants, and names can be duplicated or truncated. PlayerId and UObject/FName identity are session state, not durable account identities. Unverified sources stay listed as planned or experimental rather than being presented as collected statistics.
