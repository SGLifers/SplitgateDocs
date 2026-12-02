# Native reference datasets

These are sanitized documentation inventories, reviewed December 1, 2026 against game build 3.1-643074. They are not a game SDK, install pack, player dataset or API response contract. Start with the [native reference](../../docs/native/README.md).

| File | Contents / provenance |
| --- | --- |
| `base-modes.json` | 88 SGL game-saved bases, native variant IDs, normalized template hashes and pinned payload links. |
| `settings-audit.json` | 180 mappings: SGL adapter ID, native option/property, wrapper shape, observed UI descriptions/endpoints, known adapter choices, per-base phase/category visibility and hover/endpoint evidence. |
| `game-options.json` | 72 option classes / 272 immediate serialized properties from those bases. Recursive shapes are JSON evidence only; an empty array/object cannot establish an element's native schema. |
| `reflected-types.json` | 151 game-native classes/structs from bounded local metadata discovery, plus 25 upstream configured engine layouts. No instances, player values, addresses or runtime FName indices. |
| `loadout-items.json` | 73 asset identifiers from SGL's catalog and upstream GUID research, retaining the distinction between supported catalog selections and upstream-only listings. |
| `statistics.json` | 40 current/derived/experimental/gap entries, 25 known medal code labels, 32 definition-only compiled gameplay-stat tag strings, and their overlapping 44-name research tag inventory. |

All datasets use `schemaVersion: 1`. The inventories record the reviewed `gameBuild`; source commits/URLs and limitations are included. The [source review](../../docs/native/sources-and-gaps.md) records revision/access boundaries, including private service logic reviewed locally.

Native property names, asset IDs, menu evidence and metadata shapes are distinct from SGL IDs, expanded editor limits, Discord identities, public metric IDs and derived totals. UI endpoints are not engine limits; selected template values are not necessarily unmodified defaults. Full stat contexts are not flattened into aggregate values.

The setting/base/option/item inventories were extracted from pinned public source inputs; UI-specific metadata was preserved instead of reinterpreted. Reflection data was allowlist-extracted from local discovery using only type names and property/signature metadata. The original local artifacts are intentionally not in this repository. Runtime-specific identifiers were discarded, rather than masked and published.

To update a table, update its dataset with evidence, then run:

```text
python tools/render_native_indexes.py
python tools/validate_native_reference.py
```

The renderer has no game/network dependencies. Validation checks cross-references, inventory consistency, generated tables and examples. It does not certify runtime behavior or substitute for controlled gameplay verification.
