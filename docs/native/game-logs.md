# Game logs

Windows default:

```text
%LOCALAPPDATA%\PortalWars2\Saved\Logs\PortalWars2.log
```

The current parser is [SGL StatisticsLog.cs](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsLog.cs). The older [SplitStats log reference](https://github.com/SGLifers/SplitStats/blob/3ead7628fd070d10dc2b64f14e451956434f6e65/LOG_DATA.md) documents additional diagnostic categories, but its screenshot and timestamp assumptions must not be mistaken for current memory-collector behavior.

## Record envelope

Synthetic record:

```text
[2026.12.01-20.00.00:000][  1]LogGF1047Experience: Starting experience load (SERVER): Default__EXP_KOTH_C
```

The recognized prefix is `^\[(\d{4}\.\d{2}\.\d{2}-\d{2}\.\d{2}\.\d{2}:\d{3,6})\]\[\s*\d+\]`, followed by an exact category and `: ` separator. The bracketed integer is not a player, team or match identifier. Messages quoted in chat are not events from the quoted category. Outcome continuations are exceptional unprefixed lines.

**Clock:** the current SGL observation retains the original timestamp with `clockStatus: unverified` and does not assert an offset or UTC match start/end. A dashboard's UTC receipt/date is different evidence. Some legacy adapters assume UTC; that assumption has not established the game's clock semantics. Preserve raw timestamps and source byte positions until independently verified.

## Lifecycle and authority

| Exact category/message | Native fact | Reading rule |
| --- | --- | --- |
| `LogLoad: LoadMap: <asset>?<options>` | Unreal world asset path | Split at `?`; a new load interrupts an unfinished match and clears participant-name context. `?listen` alone is not sufficient authority proof. |
| `LogNet: Join succeeded: <name>` | Observed participant display name | Bound to the current stream/map; not an account identity or proof of final participation. |
| `LogGF1047Experience: Starting experience load (SERVER\|CLIENT): Default__EXP_<name>_C` | Experience and local source role | A playable experience opens a match/round. A later CLIENT role after SERVER loses authority. |
| `EXP_Intermission_Generic` | Intermission | Keep the current match open. |
| `EXP_PreGame_Generic`, `EXP_PreGame_Hangman` | Pregame boundary | End an unfinished previous match; do not create a completed match. |
| SERVER `EXP_PostGame_Generic` | Final postgame boundary | Complete only with valid closed outcomes and continuous host authority. Also requests the bounded native scoreboard read. |
| `LogExit: Preparing to exit`, `Preparing to exit.`, `Exiting.` | Exit | Interrupt collection; an exit is not a completed game. |

The exact experience regex permits 1–96 ASCII alphanumeric/underscore characters. File rotation, truncation, replacement, process change and lost continuity must invalidate the source generation. Current SGL does not reconstruct an in-progress match after attaching late. A match identity built from collector/generation/start offset is **an SGL identity**, not a native global match ID.

## Round outcomes and score grammar

Synthetic complete block:

```text
[2026.12.01-20.05.00:000][  1]LogGF1047Experience: SetExperienceOutcome called:
Tag: Experience.Outcome.Winner
Reason: Experience.OutcomeReason.ScoreLimitReached
Winners:
  - Team_0
Scores:
Team_0 = 50
Example Player = 24
Team_1 = 43
Another Player = 7

[2026.12.01-20.05.01:000][  1]LogGF1047Experience: Starting experience load (SERVER): Default__EXP_PostGame_Generic_C
```

| Member | Type/meaning | Constraints |
| --- | --- | --- |
| `Tag` | Outcome gameplay-tag text | Observed `Experience.Outcome.Winner` and `Experience.Outcome.Draw`; keep unfamiliar tags unresolved. |
| `Reason` | Reason gameplay-tag text | Examples include `ScoreLimitReached`, `BombDetonated`, and `Takedown.TeamWipe` under `Experience.OutcomeReason`. Not sufficient alone to identify the mode. |
| `Winners` | Ordered labels after `- ` | `Team_N` references an actual game team ID; other labels may be FFA player names. Preserve ambiguity and multiple winners. |
| `Scores` | Ordered `<label> = <finite signed decimal>` entries | `Team_N` labels are team scores; other labels are player-labeled outcome scores. These are not named kills, damage, XP or hill-time columns. |

In SGL a blank line or new timestamp closes the current outcome block. The current bounds are 100 outcomes, 64 winners and 128 scores per outcome. These are parser protections, not native engine maxima. An unfinished playable round at postgame invalidates a complete result.

Multiple Takedown rounds belong to one match. Overall results count explicit round wins; summing round points or taking only the last round is incorrect. Draws, ties, unsupported mode rules and missing rounds remain distinct. Arena Royale is the narrow scoreless exception: explicit `Hangman` experience, winner tag, `Takedown.TeamWipe` reason, valid `Team_N` labels, and final authoritative postgame. A `Takedown` reason in Hangman does not change the mode to Takedown.

## Experience names versus mode names

| Playable experience | Current family |
| --- | --- |
| `KOTH` | King of the Hill |
| `Domination` | Domination; more than two verified native non-FFA groups may refine it to Multi-team Domination |
| `Takedown` | Takedown |
| `Hangman` | Arena Royale |
| `MultiteamHotzone` | Multi-team Hotzone |
| `Firecracker` | Firecracker |
| `GunGame` | Gun Game |
| `Hotzone` | Hotzone |
| `TeabagConfirmed` | Teabag Confirmed |
| `Splitball` | Splitball |
| `Deathmatch` | Generic Deathmatch until additional native evidence distinguishes FFA, teams or a named preset |

An experience family is not a complete preset/rule configuration. Use [GameState.GameVariant.VariantName](scoreboards-and-memory.md#mode-and-map-metadata) and the [88 saved variant IDs](base-modes.md) for the supported distinctions. Do not identify a mode from the host's spinner selection or Discord announcement.

## Medals and other log evidence

```text
[2026.12.01-20.02.00:000][  1]LogGF1047Medal: Awarding MD_ThroughPortalKill to Example Player
```

`LogGF1047Medal` with `^Awarding (\S+) to (.+)$` supplies the medal code and recipient name. Count source events once by stream position; repeated capture/upload of the same event is not another medal. Resolve a recipient only when the name is unique within the match. Keep unknown `MD_*` codes instead of dropping them. Current SGL caps one match at 20,000 medal events. See the [known-code inventory](statistics.md#medals).

| Other category | Available evidence | Limit |
| --- | --- | --- |
| `LogGF1047Attribute` / health-component death event | Diagnostic death-event occurrence and attribute activity | A count of log death messages does not establish named K/D/A. The current SGL parser does not upload it as per-player deaths. |
| `LogNet`, `LogOnline` | Join/login/connection/service context | Network addresses, connection identifiers and login material are not statistics or Discord identity proof. Do not publish raw records. |
| `LogGF1047Inventory`, `LogGF1047QuickBar`, `LogGF1047ItemAttachment` | Runtime item/attachment activity | No validated final inventory or attachment-stat extraction in current SGL. |
| `LogGF1047GameFeatureActivation` | Feature-loading evidence | Not a verified full mode/rules mapping. |
| Announcer, portal subsystem, sublevel, cinematics, cosmetics, scheduler | Environmental or presentation events | No established final-stat mappings; portal subsystem logs do not currently establish portals walked through. |

## Reading without losing context

Read incrementally as UTF-8, retaining incomplete trailing bytes/lines until complete. Save byte offsets, source identity and parser state together. SGL rejects a line over 65,536 UTF-8 bytes. Do not read only the last outcome with a loose search: that loses rounds, map context, role transitions and duplicate-name evidence.

Known limitation at the reviewed commit: if collection begins after `LoadMap`, the log map may remain null. A native scoreboard may attach locally, but `StatisticsScoreboard.SupportsUpload` still requires a nonempty log map. A later map/title read does not automatically repair this gate. Separately, creating the collector output directory on first installation was fixed for SGL 0.6.6; that directory fix does not prove the runtime loaded or recover a missed match.
