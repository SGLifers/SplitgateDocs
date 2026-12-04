# Postgame scoreboards and memory

Example read paths are documented in [worker.lua](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/worker.lua), [scoreboard.lua](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/scoreboard.lua) and [response-validation code](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsScoreboard.cs). The values reside in existing view-models and can be read directly.

## Select the active host world first

1. Resolve the current world using UEHelpers; fall back to `PortalWarsGameInstance:GetWorld()`, then a unique world among scoreboard candidates. Multiple live candidate worlds mean unavailable.
2. Require a valid `world.AuthorityGameMode`. A client can have UI data without authoritative access to all server statistics.
3. Check `world.GameState.CurrentExperienceBlock.TagName` for postgame. The observed postgame tag is exactly `Experience.Name.PostGame`; a broad substring match alone is weaker evidence. Never treat an intermission board as a complete match.
4. Enumerate the exact class `Class /Script/PortalWarsUI.PortalWarsUIMatchStatusViewModel`, exclude `Default__` objects and require an owning path containing `.BPC_GS_VMC_PostGame_C_`.
5. Require **exactly one** matching board whose `GetWorld():GetAddress()` equals the active world address. Equal world names are insufficient: old worlds can remain alive with the same name.

`FindAllOf` missed some live controller-retained instances in this runtime; a bounded `ForEachUObject` pass can find those instances. Bind a read to the process ID/start time, active world, build and postgame boundary. Stale responses from another process/world/match must be rejected.

## Native field paths

Types below describe the observed read shape. The [reflection inventory](reflected-types.md) contains the available property-class metadata, inherited fields and selected signatures.

| Owner/path | Read shape | Meaning and caveats |
| --- | --- | --- |
| `world.GameState` | UObject reference | Active game state; do not use a resident main-menu or previous-world state. |
| `board.ScoreboardStatNames` | Array of text | Displayed column labels in order; read each as text with `ToString()`. |
| `board.TeamVMs` | Array of team view-model references | Display grouping, including FFA layouts; grouping does not identify the winner. |
| `board.CurrentRoundNumber` | Numeric round value | Raw UI round field; not itself an outcome history. |
| `board.bIsFreeForAll` | Boolean | Distinguishes free-for-all layouts from team layouts. |
| `team.TeamPlayerVMs` | Array of player view-model references | Roster represented by that board; may omit players who left earlier. |
| `team.TeamData.Name` | Text | Displayed team name such as Alpha, Bravo or Charlie; not derived from array order. |
| `team.TeamID.TeamID` | Integer | Actual game team ID. The examined read path accepts IDs 0–31; this is a validation bound, not a proven complete native enum. Interpret team IDs only for non-FFA. `Team_2` in a log outcome refers to ID 2, not the second displayed group. |
| `team.GameScore`, `team.RoundScore` | Numeric raw fields | Local diagnostic values; not the authoritative replacement for logged outcomes/round aggregation. |
| `player.InternalPlayerState` | PlayerState reference | Links the UI row to the game's player state. |
| `ps.PlayerNamePrivate` | String | Native game display name; can be truncated/duplicated/spoofed and is not a persistent account ID. |
| `ps.PlayerId` | Integer | Session-local game identifier; not a persistent cross-match identity. |
| `ps.bIsABot` | Boolean | Native flag distinguishing a bot row from a human row. |
| `player.bIsLocalPlayer` | Boolean | Marks the local player row. |
| `player.InGameStatsVM` | Stats view-model reference | Supplies displayed cells and raw diagnostic fields. |
| `stats.ScoreboardStats` | Array of strings/text | One displayed cell per position. Join to `ScoreboardStatNames` by position; preserve raw strings. |
| `stats.Score` | Numeric raw field | Diagnostic; not interchangeable with every displayed Score column. |
| `stats.KillPlusAssistCount` | Numeric raw field | Does not establish a separately verified assist count. |
| `player.GameScore`, `player.RoundScore` | Numeric raw fields | Local diagnostics, not automatically kills or match score. |

Example reader bounds are 32 labels/cells, 32 team groups and 64 total player rows. These bounds protect inspection and do not establish engine limits. Empty/mismatched labels, invalid references or ambiguous boards remain unavailable. A cell beyond the label array has no established label; do not invent its statistic. Duplicate labels are not unique metric mappings.

## Observed layouts

| Layout | Observed displayed statistics | What is not established |
| --- | --- | --- |
| Common team Deathmatch / Takedown / sniper variants | XP, Kills, Damage, Deaths | Separate assists, accuracy, winner or named round results from these columns alone |
| King of the Hill | XP, Kills, Damage, Deaths, Hill Time | The observed integer Hill Time was confirmed against **17 seconds** in game; arbitrary other timers are not covered by this check |
| Domination / Multi-team Domination | XP, Kills, Damage, Deaths, Captures | Capture semantics must stay mode-scoped |
| Multi-team Hotzone | XP, Kills, Damage, Deaths, Captures | Exact mode/variant still needs native name evidence where generic experiences overlap |
| FFA One in the Chamber | Score, XP, Kills, Damage, Deaths | Displayed Score is not inferred to equal Kills |
| Gun Game | Score, XP, Damage, Deaths | No Kills column in the inspected layout; do not synthesize it from Score |
| Arena Royale | XP, Kills, Damage, Deaths | These columns do not supply assists, precision hits or other native-store counters. Exact placement and revives remain unverified. |

This is an observed-layout list, not a promise of identical columns in every preset or build. Interpret each unique displayed label in its own mode. Score is mode-specific; it must not be assumed to mean kills. Splitball capture-column semantics need independent verification.

## Mode and map metadata

Native mode label:

```text
world.GameState.GameVariant.VariantName
```

Read its text and preserve it as native evidence. The saved `Variant` primary-asset identifier is a different representation. Native names resolve such cases as Multi-team Big Head Snipers without asserting every custom override.

For standard maps, logs and the active world contain asset paths. `/MAP_Ozone_Night/Ozone_Night_Main` can be normalized to **Ozone Night**; a presentation alias table may apply further explicit names. The friendly label is derived, not a separate native ID.

For custom maps, the world may still be Wet Ocean. The [metadata reader](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/metadata.lua) uses:

| Native path | Read/use |
| --- | --- |
| `GameState.MapContentDefinition.FileId`, `.SaveId` | Loaded content identity; observed as nonzero UUIDs. |
| Lobby `GameConfig.GameMapInfo` | Selected host map view-model; validate its ownership chain. |
| `GameMapInfo.AuthoredAssetInfo` | Exact authored-asset view-model (`PortalWarsUIAuthoredAssetInfoViewModel`). |
| `AuthoredAssetInfo.AssetName`, `.AuthorName` | Selected map title and author text. |
| `GameMapInfo:GetMapAsOnlineGameContent()` | Selected content's FileId and SaveId; both must equal the loaded IDs. |

Require one unique matching lobby candidate, the expected map/asset ownership references and current-world evidence. A selected lobby title alone may be stale. Content wrapper enum names can differ while both identifiers agree. Missing/ambiguous IDs or a mismatch produce unknown, not the last selected title. The relationship between named import identifiers such as `custom-map` and loaded native content IDs remains unverified; do not assume they share the same representation.

## Arena Royale zones

The loaded Hangman parent world (for example `/MAP_HangmanR3/HangmanR3_Main`, Split Worlds) is not the arena name. [arena.lua](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/arena.lua) checks current-world objects only:

- `PortalWarsHangmanZoneViewModel.HangmanZoneName`: zone name text.
- On that model, `bIsMostVoted` plus `PreGameVotes > 0`: evidence of the selected voted zone.
- `WBP_HUD_CurrentHangmanZone_C.DataContext.CurrentHangmanZone`: current-player zone fallback when no voted zone exists.

Use one distinct voted name first. With no voted name, one distinct current-zone name is accepted. Ties, conflicting/missing candidates and resident unused zones remain unavailable. A voted starting arena and the local player's later location are different observations; retain the source (`voted_zone` or `current_zone`). An example inspection bound is 64 zone models; this is not a native limit.

## Outcomes and identities

Associate winner labels from authoritative outcomes with native game team IDs and player rows. UI order, color, highest XP and bot flags cannot establish a winner. FFA winners need unambiguous player-label evidence and must not inherit invented team names. Arena Royale requires matching the final Hangman outcome to the actual native team IDs; see [per-match results](statistics.md#per-match-results).

Game names, PlayerId and UObject/FName identities are not stable account identities. Preserve duplicate names and missing participants. A final scoreboard may omit players who left earlier in the match.
