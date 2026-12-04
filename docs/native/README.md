# Native game data reference

Reviewed **December 1, 2026**, primarily against **Splitgate: Arena Reloaded / PortalWars2 build 3.1-643074**, Windows x64. Individual-match statistics were refreshed **December 4, 2026**. This reference describes the game's logs, memory structures, saved content and read methods. It documents known structures, rather than claiming to be a complete engine SDK.

## Start here

| Reference | Contents |
| --- | --- |
| [Individual-match statistics](statistics.md) | Identified and planned match data, source, units, verification and read status; career aggregates excluded |
| [Game logs](game-logs.md) | Record grammar, match/round lifecycle, outcomes, scores, medals, names, and parser limitations |
| [Postgame memory](scoreboards-and-memory.md) | World selection, scoreboard view-models, player/team fields, mode names, custom maps, and Arena Royale |
| [Native stat stores](experimental-counters.md) | Full and minimal stat stores, seven initially verified counters, gameplay tags, sparse-map layout and remaining semantics |
| [Runtime and reflection](runtime-and-reflection.md) | Build pinning, UE4SS inspection, reflected types, customized engine layouts, and read-only examples |
| [Gamemodes and loadouts](gamemodes-and-loadouts.md) | Payload structure, rule inheritance, wrapped settings, loadout slots, and item identifiers |
| [Cloud saves and maps](cloud-saves-and-maps.md) | Manifest, versioned archives, map/prefab containers, screenshots, and bounded inspection |
| [Other native systems](other-native-systems.md) | Player/controller, attributes, death context, movement, lobby/chat and career models referenced by upstream mods |
| [Evidence and open questions](sources-and-gaps.md) | Source references, evidence limits, known failures and remaining gaps |

## Searchable inventories

| Inventory | Coverage in this snapshot |
| --- | --- |
| [Base modes](base-modes.md) / [JSON](../../data/native/base-modes.json) | 88 game-saved View All presets; exact variant IDs and source hashes |
| [Setting mappings](setting-mappings.md) / [JSON](../../data/native/settings-audit.json) | 180 native setting entries, observed menu metadata and per-preset/per-phase visibility |
| [Serialized option classes](game-options.md) / [JSON](../../data/native/game-options.json) | 72 native option classes with 272 immediate serialized properties, including fields without an editor |
| [Reflected types](reflected-types.md) / [JSON](../../data/native/reflected-types.json) | 151 game classes/structs, reflected fields and selected function signatures; 25 upstream engine layout profiles |
| [Loadout items](loadout-items.md) / [JSON](../../data/native/loadout-items.json) | 73 native asset identifiers from game-save and GUID research |
| [Statistics JSON](../../data/native/statistics.json) | 42 match-source/research entries, 33 known medal codes, separate verification/read statuses and context dimensions |

The [115-setting video transcription](../settings/advanced-settings.md) covers one Standard Rules recording. The later 180-entry inventory includes mode-specific controls and saved properties across 88 presets. Some saved properties are absent from a preset's menu. These counts describe different inventories; neither count is the number of independent game modes or native statistics.

## Evidence levels

- **Observed game value:** a displayed or logged value was checked against match evidence. Availability depends on mode, authority, build and displayed columns.
- **Controlled verification:** counted actions matched native counters in a documented trial; remaining weapon/reset coverage is explicit.
- **Observed metadata/value:** a reflected field, compiled definition or native value was found. This does not establish its lifetime, units, completeness or safe aggregation.
- **Unverified semantics:** a field or read method is known, but its units, reset behavior or gameplay meaning still need controlled verification.
- **Source reference:** research code or configuration accesses the structure. Its behavior has not necessarily been independently reproduced.
- **Derived:** calculated from native evidence; there is no claim of a matching native counter.
- **Unknown:** retain missingness. Never substitute zero, a neighboring column, display order or a guessed team.

Examples use synthetic names and identifiers. The reference contains type metadata and file-format facts, without player records, live memory addresses or original private logs.
