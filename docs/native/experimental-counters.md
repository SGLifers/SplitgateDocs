# Native stat stores

Reviewed December 13, 2026, for Windows x64 build **3.1-643074**. The full map contains seven original counters with initial gameplay verification, a verified Gun Game kill source, and observed headshot/MVP counters. The optional teabag reader still lacks positive-count verification. A readable number alone is not a final-match total. [Verification evidence and planned reads](statistics.md) distinguish these cases.

## Two different stat stores

| Store | Read path | Evidence and limit |
| --- | --- | --- |
| Minimal replicated entries | `PlayerState.ReplicatedStatsContainer.Items` | Reflected array; observed Damage, Score and KillsAndAssists. May be useful on clients, but is not the full per-player store. |
| Full native stats | Host `GF1047PlayerState` native map at build-specific offset `1648` (`0x670`) | Contains contextual keys and double values. A named ordinary reflected property for this map was not found in the inspected metadata. Clients can have an empty full map. |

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

Observed 80-byte sparse-map header observed in this build:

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
| `Assists` | Implemented; positive bot counts observed | Individual assist events not independently counted; mode/reset coverage remains limited |
| `ShotsFired` | Implemented; controlled Cadence counts matched | Trigger vs projectile vs burst/pellet, weapon/death/round resets |
| `Hits` | Implemented; controlled five-hit trial matched | Other weapons, multiple pellets/targets, friendly/self/object hits |
| `PrecisionHits` | Implemented; two controlled head hits matched | Broader weapon semantics; not headshot kills |
| `Reloads` | Implemented; completed reload counts matched | Started/partial/canceled reloads and auto-refill |
| `PortalsFired` | Implemented; two successful portal shots matched | Failed shots and replacements |
| `PortalsPlaced` | Implemented; two successful placements matched | Replacement and auto-created portals |
| `Damage`, `Deaths`, `Kills`, `KillsAndAssists`, `Score`, `MedalsAwarded`, `QuickSwapKills` | Related native names/values identified in research | Native contexts and their relation to final displayed totals are not fully validated |
| `HangmanSequencesSurvived`, `HangmanClosingSequencesSurvived`, `HangmanTeamSequencesSurvived`, `HangmanTeamClosingSequencesSurvived` | Compiled/native definition names identified | Availability as per-match values and gameplay semantics not verified |

The [statistics inventory](statistics.md) distinguishes observed names, displayed values and unverified interpretations. This is not an exhaustive list of every FName in the executable.

## Reading the full store

Prefer reflected properties for fields that expose them. For the unreflected map, a [read-only implementation example](https://github.com/SGLifers/SGL/blob/d7f55d7b3fdbd270a8542a202d4c74c3d4f09e1f/src/SGL.Core/StatisticsNativeCounters.cs) validates the executable, PlayerState ancestry and known reflected anchors before following the build-specific map offset. Observed anchors are `PlayerTags = 1464` and `ReplicatedStatsContainer = 1968`.

Use existing tag names with explicit `FName(name, EFindName.FNAME_Find)`; inspection does not require creating names. Validate class, outer, FName index/number and current-world identity before reading a PlayerState. On Windows, `PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION` (`0x1010`) and `ReadProcessMemory` suffice for an external read; write access is unnecessary.

Bound allocations and total bytes read. Verify Context key/value metadata, sparse allocation flags, finite values and stable object/header/entry bytes before and after the read. The example limits include 1,024 stat slots, 64 context slots and 8 MiB total read bytes. These are protective reader budgets, not game limits. Integer/nonnegative checks are suitable only for the particular candidate counts being examined; the underlying native value is a double.

Preserve separate contexts and their named dimensions. Runtime FName indices/numbers are local identifiers, not stable tags or player identities. A hash of unresolved indices is also runtime-specific. The known dimensions are team, optional platform, game mode, variant category, map, map category, weapon, faction and optional Arena Royale biome. The [named-context example](https://github.com/SGLifers/SGL/blob/1be342c540fa5f97362b28345080732c40f6cf25/src/SGL.Core/StatisticsNativeProjection.cs) rejects unsupported dimensions, incompatible non-weapon contexts and repeated stat/weapon keys. Its biome handling has saved-capture checks, with fresh automatic gameplay validation pending.

Do not blindly sum overlapping match/life/round/weapon contexts. Initial Cadence trials do not establish every reset or weapon convention. An absent entry is unknown rather than zero. Detailed controlled evidence is in [contextual native counters](statistics.md#contextual-native-counters).

## Portal traversal research

**Portals walked through is still unavailable.** It differs from portals fired and portals placed. Passive 0→13 trials did not establish a cumulative counter. Matching a byte equal to 13 is not evidence by itself; positions and unrelated values can coincide.

`GF1047TeleportableComponent:GetLastTeleportTime` exposes a last-teleport timestamp, not a count. Upstream `RepMoveWithCharacterState.TeleportMoveIndex` is movement state, not a verified monotonic traversal total. Changes may be wrapped, reset, skipped or caused by other teleport mechanics.

The attempted `GF1047Character:ServerTeleportCharacter` UE4SS hook caused two repeatable access-violation crashes, including a minimal callback. It was disabled. Do not treat it as a working collection recipe. Its availability as a reflected function does not establish a safe hook point.
