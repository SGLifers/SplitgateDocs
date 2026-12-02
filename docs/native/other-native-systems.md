# Other native systems referenced by mods

These read paths come from the reviewed [Splitgate-Mods source](https://github.com/Splitgate-Architects/Splitgate-Mods/tree/c425739a49f46d4d07dfe719ce6a729b12a854c9). They expand the research index beyond SGL's current extraction. **Upstream implementation is evidence of an attempted access path, not independent verification of every field, fallback or derived statistic.** SGL does not currently import these mods' local career totals.

## World, controller and player state

[sg2_core.lua](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/shared/sg2_core.lua) resolves a local-player/controller path and uses GameplayStatics to find the active game state, with bounded fallback discovery. Important references:

| Path | Read shape/use | Caution |
| --- | --- | --- |
| Local player → `PlayerController` → `PlayerState` | Current local player state | Bind it to the active world rather than a cached menu controller. |
| `GameplayStatics:GetGameState(context)` | World game-state reference | Context must belong to the current world. |
| `GameState.PlayerArray` | Array of PlayerState references | Replicated roster, not a complete historical participant list. |
| `PlayerState.PawnPrivate` | Current pawn reference | Can disappear/change at death, respawn and travel. |
| `PlayerState.TeamID.TeamID` | Native team identifier | Do not treat the display grouping ordinal as this ID; special sentinel values need validation. |
| `PlayerState.PlayerNamePrivate`, `PlayerId` | Name and session integer | Neither is a durable Discord identity. Upstream name-based keys are a policy, not native authentication. |
| `World.AuthorityGameMode` | Host/server game-mode reference | No valid reference on ordinary client worlds. |

The core explicitly avoids treating `PlayerId` as stable across matches and avoids unsafe direct FUniqueNetIdRepl access. An object address is useful for same-runtime identity checks only. Platform/account identifiers, even if available elsewhere, should not be inferred from a native username.

## Bot, movement and Map Lab configuration

These additional references are useful for locating native configuration. They are settings/runtime state, not new match statistics. Inspect the reflected class and current owner before reading a member; a name occurring in source does not establish a portable field offset.

| System / source | Native references | Reading boundary |
| --- | --- | --- |
| [LabBudget](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/LabBudget/Scripts/main.lua) | `/Script/CreativeCore1047.Default__CC1047Config.BudgetLimit` | Config default object's Map Lab budget; not current map complexity or a player statistic. The upstream mod writes it; inspection need only read it. |
| [BetterBots](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/BetterBots/Scripts/main.lua) | `AIF1047AISubsystem`, `AIF1047GameOptions_PortalOptions`, bot controller/blackboard/HTN references, `ActiveDifficultyScaling` and difficulty debug/config objects | Current AI state and native option objects. Fields such as Difficulty, DifficultyRange, AdaptiveDifficulty, Parameters and CurrentHTNAsset belong to their specific owner chains in source, not one assumed BotDifficulty struct. Native DLL internals are not reconstructed from their names. |
| [HostMutators](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/HostMutators/Scripts/mutators.lua) | Default `AIF1047BotSpawningComponent`, `MaxBots`, `bSpawnCustomAmountOfBots`, `SpawnedBotList`; world gravity and pawn movement/attribute references | Spawn configuration/list and live modifiers, not historical participation. Native serialized bot settings are indexed separately in [game options](game-options.md). |
| [WallRun](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/WallRun/Scripts/main.lua) | Pawn `bIsWallRunning`, `bWallJumped`; `CharacterMovement.WallRunInfo`, `.JumpInfo`; option properties `EnableWallRun`, `EnableWallJump` | Live movement state/config, not wall-run time/distance statistics. WallRunInfo references MaxSpeed, TerminalSpeed, WallRunGravityScaling, MaxWallDistance, MinWallRunSpeed and Cooldown. Native console-variable access in the mod's DLL is a separate build-dependent mechanism. |

Map selection sources also reference `GameMapViewModels`, page/provider entry arrays, `MapAssetId`, `PrimaryAssetName` and `UgcId`. These can help inspect lobby content lists but do not replace the loaded-world identity checks. Map travel and feature-enabling functions modify the game; this reference does not treat a callable setter or native plugin export as a read API.

## Gameplay Ability System attributes

[HostDiagnostics](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/HostDiagnostics/Scripts/diagnostics.lua) reads `PlayerState.AbilitySystemComponent` and attribute-set references:

| Attribute set | Referenced members |
| --- | --- |
| `MovementAttributeSet` | `MaxSpeedModifier`, `GravityMultiplier`, `JumpZVelocityMultiplier`, `MaxAccelerationModifier`, `BonusSprintSpeedModifier`, `ThrusterRechargeRateMultiplier` |
| `CombatAttributeSet` | `OutgoingDamageMultiplier`, `IncomingDamageMultiplier` |
| `HealthAttributeSet` | `Health`, `MaxHealth` |

Read an attribute's `BaseValue` and `CurrentValue` separately. These are current gameplay state/modifiers, not cumulative match statistics and not automatically equal to serialized game-option values. Availability and authority depend on the object/replication state. The diagnostics also enumerate `GameMode.ExperienceStateMachine`; enumeration does not prove all transition functions are safe to call.

## Death context, hit evidence and movement

[BetterUI's tracker](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/BetterUI/Scripts/stats_tracker.lua) references:

| Path/function | Possible native evidence | What it does not prove |
| --- | --- | --- |
| Pawn `HealthComponent.DeathInfo` | Current death state and `ContextHandle` | Complete durable kill feed, or every death between samples |
| AbilitySystemBlueprintLibrary `EffectContextGetOriginalInstigatorActor`, `EffectContextGetInstigatorActor`, `EffectContextGetEffectCauser` | Instigator/causer actors from the effect context | A guaranteed final killer identity in every damage mode |
| `EffectContextGetHitResult` → `BoneName` | Bone associated with a hit result | A verified precision-hit or headshot-kill counter merely because the string contains “head” |
| Pawn `GetLastDamagedBy()` | Last damaging actor fallback | Final kill credit, assist credit or all damage participants |
| Actor `PlayerState`, `Instigator`, `GetOwner()` | Possible actor-to-player reference chain | Identity if the chain is stale/ambiguous or another actor owns it |
| Pawn `RepMoveWithCharacterState.TeleportMoveIndex` | Movement teleport-state changes | Cumulative portals walked through |

BetterUI computes local headshots, streaks, multikills, paybacks and portal/flank classifications from transitions, time windows and fallbacks. It also derives assists from its tracked kills and replicated KillsAndAssists. **Those are mod calculations, not additional verified native counters.** A few seconds near a teleport is not equivalent to the game's medal rules. Do not merge these totals with log medals or publish them as SGL-verified data.

## Outcomes and MVP candidates

The tracker reads `GameState.RoundOutcomes.Outcomes[]`, each entry's `Outcome`, then `Outcome.Winners[]` participants with `Player` and/or `TeamID.TeamID`. It also inspects `Outcome.Tag.TagName` and `GameState.CurrentExperienceBlock.TagName`. These are useful candidates for a future memory-only outcome reader; SGL's current authoritative result path remains the [log outcome parser](game-logs.md).

`GF1047ScoreMVPComponent.MVPSelectedPlayerState`, found through `GetComponentByClass`, is a candidate native MVP selection reference. Its presence does not prove every mode awards an MVP or that the component persists through capture. No current SGL public MVP metric is established. Upstream fallbacks that compare player score, infer a draw from an empty winner list or default unavailable values to zero must not be imported as verified result rules.

## Lobby, chat and map models

Upstream core and diagnostics inspect custom-lobby config/player view-models, `GameConfig`, `GameMapInfo`, authored-asset metadata and map lists. The narrower SGL [loaded-ID cross-check](scoreboards-and-memory.md#mode-and-map-metadata) is required before attributing a selected custom title to the loaded match.

The chat model supplies `ChatEntries[]`; entries expose `Message`, `SenderPlayerName` and `bSenderIsLocalPlayer` in the reviewed core. These are presentation/message observations. Chat text is not a trusted game event, username-based moderation is not account authentication, and the mods' shared-variable command bus is not a native match-statistics channel.

## Career UI models

[career_stats.lua](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/SplitgateMods/BetterUI/Scripts/career_stats.lua) targets `WBP_S_Career_Stats_C` and its `DataContext`:

- `SelectedLayoutCategoryTag.TagName` selects a category.
- `RowVMs` and stat-entry objects expose names such as `StatEntry.StatName`; UI widgets include `DEB_StatRows`, `TXT_StatName` and `TXT_StatValue`.
- `SeasonFeaturedStatVMs`, radial-stat widgets, `RecentMatchScoresPerMinute`, average-score UI and `TimePlayedTimer` are presentation surfaces.

The mod populates those surfaces from its **own `local_stats.json`**. Reading their displayed values with BetterUI enabled therefore does not recover an authoritative pre-shutdown career database. Legacy top-100 CSV/race archives and manual ranked submissions also remain separate datasets, not evidence that the current game exposes all of those totals through memory.

The [reflection index](reflected-types.md) lists additional stat-definition, UI, scoreboard, scoring and bot-related types discovered by SGL. Those metadata-only entries are available for future inspection; unlisted types and unreflected native fields remain outside the current inventory.
