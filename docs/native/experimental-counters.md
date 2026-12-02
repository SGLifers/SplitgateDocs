# Experimental native counters

**Status: verification deferred.** SGL's public main collector does not yet publish assists, shots fired, hits, precision hits, reloads, portals fired or portals placed. An opt-in local reader exists on the [native-counter pilot commit](https://github.com/SGLifers/SGL/commit/0301f3949ad94af1542c06e1bc12b8f195e974af); synthetic reader tests and a built preview are not controlled gameplay verification. Nothing in this reference enables that pilot.

## Two different stat stores

| Store | Read path | Evidence and limit |
| --- | --- | --- |
| Minimal replicated entries | `PlayerState.ReplicatedStatsContainer.Items` | Reflected array; observed Damage, Score and KillsAndAssists. May be useful on clients, but is not the full per-player store. |
| Full native stats | Host `GF1047PlayerState` native map at build-specific offset `1648` (`0x670`) | Contains contextual keys and double values. This map is not exposed as a named ordinary reflected property in the current reader. Clients can have an empty full map. |

Do not confuse a field called `ReplicatedStatsContainer` with a guarantee that every native counter replicates to every player.

## Minimal replicated entry

Observed `GF1047ReplicatedMinimalGameStatEntry` layout on the pinned build:

| Offset (decimal) | Member | Read shape |
| ---: | --- | --- |
| 0 | `ReplicationID` | int32 fast-array bookkeeping |
| 4 | `ReplicationKey` | int32 bookkeeping |
| 8 | `MostRecentArrayReplicationKey` | int32 bookkeeping |
| 12 | `ID` | GameplayTag represented by FName |
| 24 | `Value` | double |

Prefer reflected iteration of `Items`, then `entry.ID.TagName:ToString()` and `entry.Value`. An absent entry is unknown, not zero. These minimal values can have different context/reset behavior from displayed postgame totals.

## Full key and sparse entries

`ScriptStruct /Script/GameFramework1047.GF1047GameStatsKey`:

| Offset | Member | Size/shape |
| ---: | --- | --- |
| 0 | `ID` | GameplayTag / FName, 8 bytes |
| 8 | `Context` | TMap of GameplayTag keys to FName values, 80-byte header |
| 88 | End of key | Key size 88 bytes |

Full stat-map entry stride is **104 bytes**: key at 0, double value at 88, hash bookkeeping beginning at 96. Context entries have stride **24 bytes**: GameplayTag key at 0, FName value at 8, hash-next/index fields at 16/20. Reflected `Context` metadata identifies StructProperty GameplayTag keys and NameProperty values. A tag name alone is not a unique stat key: **context is part of the identity**.

Observed 80-byte sparse-map header used by the pilot:

| Offset | Read shape | Meaning |
| ---: | --- | --- |
| 0 | pointer64 | Sparse entry storage |
| 8 | int32 | Data slot count; includes free holes |
| 12 | int32 | Data capacity |
| 16–31 | 128 allocation bits | Inline allocation bitmap |
| 32 | pointer64 | Heap bitmap when nonzero; otherwise use inline bits |
| 40 | int32 | Number of allocation bits |
| 44 | int32 | Allocation-bit capacity |
| 48 | int32 | First free slot index |
| 52 | int32 | Free slot count |
| 56–79 | Native hash metadata | Not a statistic; preserve/validate applicable layout |

Read only slots marked allocated. Iterating `0..Num-1` as a dense array can decode freed entries as real data. Check allocation count against slot count minus free count. Empty maps need no slot dereference. These offsets describe the observed profile, not a portable definition for arbitrary UE builds.

## Identified counter names

| Native tag suffix under `GameStats.Player.` | Current status | Verification still needed |
| --- | --- | --- |
| `Assists` | Value/tag observed; pilot candidate | Definition of assist, mode differences and aggregation context |
| `ShotsFired` | Value/tag observed; pilot candidate | Trigger vs projectile vs burst/pellet, canceled shots, weapon/death/round resets |
| `Hits` | Value/tag observed; pilot candidate | Hit events vs projectiles/targets, friendly/self/object damage |
| `PrecisionHits` | Value/tag observed; pilot candidate | Precision-hit definition; not automatically headshot kills |
| `Reloads` | Value/tag observed; pilot candidate | Started/completed/partial/canceled reloads and auto-refill |
| `PortalsFired` | Value/tag observed; pilot candidate | Attempted portal shots, failed placements and replacements |
| `PortalsPlaced` | Value/tag observed; pilot candidate | Successful placement, replacement and auto-created portals |
| `Damage`, `Deaths`, `Kills`, `KillsAndAssists`, `Score`, `MedalsAwarded`, `QuickSwapKills` | Related native names/values identified in research | Native contexts and their relation to final displayed totals are not fully validated |
| `HangmanSequencesSurvived`, `HangmanClosingSequencesSurvived`, `HangmanTeamSequencesSurvived`, `HangmanTeamClosingSequencesSurvived` | Compiled/native definition names identified | Availability as per-match values and gameplay semantics not verified |

The full [statistics inventory](statistics.md) distinguishes observed names, reader candidates and validated extraction. This is not an exhaustive list of every FName in the executable.

## Read-only pilot implementation

[counters.lua](https://github.com/SGLifers/SGL/blob/0301f3949ad94af1542c06e1bc12b8f195e974af/mods/SGLStatsPoC/Scripts/counters.lua) supplies schema metadata and world-bound player locators. It resolves existing tag names with explicit `FName(name, EFindName.FNAME_Find)`; creating names is unnecessary. Locators verify GF1047PlayerState ancestry and reflected field anchors `PlayerTags = 1464` and `ReplicatedStatsContainer = 1968`.

[StatisticsNativeCounters.cs](https://github.com/SGLifers/SGL/blob/0301f3949ad94af1542c06e1bc12b8f195e974af/src/SGL.Core/StatisticsNativeCounters.cs) uses Windows `OpenProcess` rights `0x1010` (`PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION`) and `ReadProcessMemory`. It checks process/start/build identity, class/outer/name identity, Context property layout, bounded sparse allocations, finite nonnegative integral candidate values, and stable headers/object/entry bytes before and after reading. Its limits include 8 MiB total reads, 1,024 stat slots, 64 context slots, 256 selected entries per player and 64 players. These are experimental reader constraints, not asserted engine limits.

Preserve separate contexts and their scope fingerprints. Runtime FName indices/numbers are local identifiers, not stable tags or account IDs. Context fingerprints cannot be meaningfully joined across sessions without resolving and verifying the named dimensions. Do not sum overlapping match/life/round/weapon contexts or calculate accuracy before their semantics are established. Experimental values, context IDs, pointers and locator data are excluded from cloud projections.

## Portal traversal research

**Portals walked through is still unavailable.** It differs from portals fired and portals placed. Passive 0→13 trials did not establish a cumulative counter. Matching a byte equal to 13 is not evidence by itself; positions and unrelated values can coincide.

`GF1047TeleportableComponent:GetLastTeleportTime` exposes a last-teleport timestamp, not a count. Upstream `RepMoveWithCharacterState.TeleportMoveIndex` is movement state, not a verified monotonic traversal total. Changes may be wrapped, reset, skipped or caused by other teleport mechanics.

The attempted `GF1047Character:ServerTeleportCharacter` UE4SS hook caused two repeatable access-violation crashes, including a minimal callback. It was disabled. Do not treat it as a working collection recipe. No replacement hook, write, game installation or new live test was performed for this documentation review.
