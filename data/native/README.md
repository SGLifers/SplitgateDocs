# Native reference datasets

These inventories describe game data observed in build **3.1-643074**, reviewed December 1, 2026. The individual-match statistics inventory was updated December 4, 2026. Start with the [game data reference](../../docs/native/README.md).

| File | Contents |
| --- | --- |
| `base-modes.json` | 88 saved View All presets, native Variant IDs, example payload links and checksums. |
| `settings-audit.json` | 180 native setting entries with option/property paths, wrapper shape, recorded values, menu descriptions/endpoints and per-preset rule-phase visibility. |
| `game-options.json` | 72 option classes and 272 immediate serialized properties. Recursive shapes describe JSON, not C++ widths. |
| `reflected-types.json` | 151 game-native classes/structs and 25 recorded engine layout profiles. |
| `loadout-items.json` | 73 native asset IDs, recorded names and descriptive categories. |
| `statistics.json` | 42 individual-match source/research entries, 33 medal codes (32 observed), nine context dimensions, 32 compiled tag strings and an overlapping 44-name gameplay-stat inventory. Includes planned reads, excludes career aggregates and historical ranked/race datasets. |

`schemaVersion` versions documentation inventories, not native game formats. Most inventories remain version 2; `statistics.json` is version 3, adding `collectionStatus`, `scopeType`, evidence references, context dimensions and verification limits. Removed aggregate entries leave gaps in the stable `stat-NNN` documentation references. `setting-NNN` and `stat-NNN` are not native identifiers. Preset membership uses the game's Variant asset IDs. Source commits and URLs provide provenance.

Observed menu endpoints are not engine limits; saved values are not necessarily defaults. Recorded enum values need not be exhaustive. Native stat context dimensions are preserved conceptually rather than flattened into totals. Metadata-only fields and definition-only tags do not establish usable final statistics.

Reflection records contain only type and signature metadata. Instances, addresses, player values and runtime FName indices are excluded. Internal world/prefab serialization and other unresolved structures remain documented as unknown.

Generated tables and cross-references can be checked with:

```text
python tools/render_native_indexes.py
python tools/validate_native_reference.py
```

These checks validate documentation consistency and synthetic format examples, not gameplay behavior.
