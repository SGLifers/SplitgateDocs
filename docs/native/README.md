# Native game data reference

Reviewed **December 1, 2026**, primarily against **Splitgate: Arena Reloaded / PortalWars2 build 3.1-643074**, Windows x64. This reference brings together the native formats and read paths used by SGL, its statistics services, and related community research. It documents known structures, rather than claiming to be a complete engine SDK.

## Start here

| Reference | Contents |
| --- | --- |
| [Statistics inventory](statistics.md) | Every currently identified statistic, its source, units, verification status, and aggregation limits |
| [Game logs](game-logs.md) | Record grammar, match/round lifecycle, outcomes, scores, medals, names, and parser limitations |
| [Postgame memory](scoreboards-and-memory.md) | World selection, scoreboard view-models, player/team fields, mode names, custom maps, and Arena Royale |
| [Experimental counters](experimental-counters.md) | Full and minimal stat stores, gameplay tags, sparse-map layout, context handling, and deferred verification |
| [Runtime and reflection](runtime-and-reflection.md) | Build pinning, UE4SS inspection, reflected types, customized engine layouts, and read-only examples |
| [Gamemodes and loadouts](gamemodes-and-loadouts.md) | Payload structure, rule inheritance, wrapped settings, loadout slots, and item identifiers |
| [Cloud saves and maps](cloud-saves-and-maps.md) | Manifest, versioned archives, map/prefab containers, screenshots, and bounded inspection |
| [Other native systems](other-native-systems.md) | Player/controller, attributes, death context, movement, lobby/chat and career models referenced by upstream mods |
| [Sources and open questions](sources-and-gaps.md) | Pinned repository review, conflicting older assumptions, known failures, and remaining gaps |

## Searchable inventories

| Inventory | Coverage in this snapshot |
| --- | --- |
| [Base modes](base-modes.md) / [JSON](../../data/native/base-modes.json) | 88 game-saved View All presets; exact variant IDs and source hashes |
| [Setting mappings](setting-mappings.md) / [JSON](../../data/native/settings-audit.json) | 180 SGL mappings, observed menu metadata, and per-base/per-phase visibility |
| [Serialized option classes](game-options.md) / [JSON](../../data/native/game-options.json) | 72 native option classes with 272 immediate serialized properties, including fields without an editor |
| [Reflected types](reflected-types.md) / [JSON](../../data/native/reflected-types.json) | 151 game classes/structs, reflected fields and selected function signatures; 25 upstream engine layout profiles |
| [Loadout items](loadout-items.md) / [JSON](../../data/native/loadout-items.json) | 73 identifiers from the SGL catalog and upstream research, with their different evidence levels retained |
| [Statistics JSON](../../data/native/statistics.json) | Machine-readable source/status distinctions and known medal codes |

The existing [115-setting video transcription](../settings/advanced-settings.md) is preserved independently. It covers one Standard Rules recording. The later 180-field audit adds mode-specific settings, native-save fields and editor extras across 88 presets. These counts describe different inventories; neither count is the number of independent game modes or native statistics.

## Evidence levels

- **Validated extraction:** used by the current collector with match evidence and validation checks. Availability still depends on mode, authority, build and displayed columns.
- **Observed metadata/value:** a reflected field, compiled definition or native value was found. This does not establish its lifetime, units, completeness or safe aggregation.
- **Experimental:** a reader or interpretation exists but controlled verification is incomplete. The seven-counter pilot is deferred and is not part of stable public statistics.
- **Upstream source:** a related repository accesses or configures the structure. Its behavior has not necessarily been reproduced by SGL.
- **Derived:** calculated from native evidence; there is no claim of a matching native counter.
- **Unknown:** retain missingness. Never substitute zero, a neighboring column, display order or a guessed team.

All examples use synthetic names and identifiers. No player records, account mappings, memory addresses or original private logs are included. Application upload envelopes, Discord identities, community catalogs and SGL backups are identified explicitly where they sit outside native game formats.
