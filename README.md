# SplitgateDocs

Community documentation for Splitgate, maintained by SGLifers. This repository is a home for references and guides covering settings, game modes, maps, and mechanics as documentation is added.

## Documentation

- [Native game data reference](docs/native/README.md) — logs, postgame memory, statistics, saved modes, loadouts, map archives and read methods, with verified and experimental evidence kept separate.
- [Statistics and availability](docs/native/statistics.md) — current extraction, native counter candidates, medal codes, derived results and known gaps.
- [Native source review](docs/native/sources-and-gaps.md) — pinned review across SGL, related statistics/configuration repositories and upstream modding research.
- [Advanced settings reference](docs/settings/advanced-settings.md) — 115 settings across nine categories, including descriptions, control types, demonstrated ranges, enum choices, and source video timestamps.
- [Advanced settings JSON](data/advanced-settings.json) — the same extraction in a structured format for tools and analysis.
- [Advanced settings frames](assets/advanced-settings/README.md) — all 553 original extracted screenshots, with a frame index and preview.

## Source and scope

The native reference was reviewed on **December 1, 2026**, primarily for Windows x64 build **3.1-643074**. It includes inventories of 88 saved base presets, 180 setting mappings, 72 serialized option classes and 151 reflected game types. It describes known native structures and how to inspect them; it does not claim a complete game SDK or verified semantics for every discovered field. [Structured datasets](data/native/README.md) retain source and evidence limitations. No player records, private logs or live memory addresses are included.

The advanced settings extraction covers the **Standard Rules** tab in game build **3.1-643074**, transcribed from a recording named **all advanced settings.mp4**. The recording is not included in this repository; timestamps refer to positions in that recording.

The reference records what was shown in that build. Selected values are not assumed to be defaults. Slider endpoints were documented where demonstrated; exact step sizes and internal precision were not established. Unknown ranges and discrepancies between descriptions and controls are called out in both formats.

## Contributing

Corrections and additional documentation are welcome. Include the game build, native field path/type, supporting source and verification method where possible. Keep observed behavior separate from assumptions and derived metrics, preserve unknowns, and update both the reference and JSON when changing the advanced settings extraction. For native inventory changes, update the dataset, regenerate the tables and run `python tools/validate_native_reference.py`. Remove personal information, account identifiers, local file paths, and credentials from contributions and supporting media.

This is an unofficial community project and is not affiliated with or endorsed by the game's developers or publishers.
