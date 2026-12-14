# Evidence and open questions

Reviewed **December 1, 2026**, with individual-match statistics updated **December 4, 2026**, primarily for Windows x64 game build **3.1-643074**. This reference separates observed game values, reflected metadata, compiled definitions and unverified interpretations.

## Evidence sources

| Game evidence | Source reference | Limit |
| --- | --- | --- |
| Log record grammar and lifecycle | [Parser example](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsLog.cs), [additional log reference](https://github.com/SGLifers/SplitStats/blob/3ead7628fd070d10dc2b64f14e451956434f6e65/LOG_DATA.md) | A parser's constraints and clock assumptions are not native engine guarantees. |
| Postgame scoreboard, mode labels, custom titles and arena zones | [Memory read examples](https://github.com/SGLifers/SGL/tree/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts) | Values depend on current world, authority, phase and loaded layout. |
| Seven contextual native counters | [Controlled/observational verification record](https://github.com/SGLifers/SGL/blob/d7f55d7b3fdbd270a8542a202d4c74c3d4f09e1f/docs/native-counter-pilot.md), [bounded read](https://github.com/SGLifers/SGL/blob/d7f55d7b3fdbd270a8542a202d4c74c3d4f09e1f/src/SGL.Core/StatisticsNativeCounters.cs) | Six counters matched controlled actions; assists had positive bot values without independently counted assist events. Other weapons and every round/life reset remain unverified. |
| Arena Royale native context | [Named-context interpretation](https://github.com/SGLifers/SGL/blob/1be342c540fa5f97362b28345080732c40f6cf25/src/SGL.Core/StatisticsNativeProjection.cs) | Biome preservation has saved-capture checks; fresh automatic end-to-end gameplay validation is pending. |
| Saved presets and native options | [Saved payload examples](https://github.com/SGLifers/SGL/tree/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Data/Bases) | Selected saved values are not necessarily defaults, UI endpoints or proven runtime limits. |
| Archive headers, members and item IDs | [File-format and GUID research](https://github.com/Splitgate-Architects/Splitgate-Research/tree/88e1d7b9160ba76834bf9757730bbe0d68a1258c) | World/prefab internals and attachment mappings remain incomplete. |
| Imported map revisions | [Revision-format reference](https://github.com/Splitgate-Architects/Splitgate-MapLoader/blob/5824e4911868b4540c94511f858bf3d436e55415/EDITING-IMPORTED-MAPS.md) | Imported originals and game-created edits can share one logical FileId. |
| Customized engine layouts and other native systems | [Runtime research](https://github.com/Splitgate-Architects/Splitgate-Mods/tree/c425739a49f46d4d07dfe719ce6a729b12a854c9) | Source accesses and configured offsets are not independent verification of every field or derived statistic. |
| Reflection APIs | [API reference](https://github.com/Splitgate-Architects/RE-UE4SS/tree/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api) | API presence does not establish game compatibility or safe function calls. |
| Advanced Settings labels/descriptions/ranges | [Video transcription](../settings/advanced-settings.md), [mode-specific inventory](setting-mappings.md) | Menu endpoints, selected values, saved values and underlying engine limits are different evidence. |

References are pinned to the inspected revisions. They support game-format facts and read methods; their surrounding software workflows do not define the game's structures.

## Metadata inventory

Bounded discovery from November 28 through December 1 supplied the [reflected-type inventory](reflected-types.md). It retains native class/struct names, property classes, struct/inner metadata, selected offsets and function parameter signatures. No instance addresses, player values, runtime FName indices or original private logs are redistributed.

The inventory is not a complete SDK. Some lists include inherited fields without identifying their declaring owner. Not all functions were enumerated, and an empty captured list does not prove a type is empty. JSON option shapes do not establish C++ field widths. Compiled string presence proves a name exists, not that a usable final statistic is available.

## Interpretation pitfalls

| Assumption | Evidence-based interpretation |
| --- | --- |
| Every `.bin` begins with ZIP `PK` | Examined mode saves have a leading `01` byte; examined map/prefab archives start at `PK`. |
| A world path identifies any map | Custom maps can share Wet Ocean; Arena Royale's parent world differs from its selected zone. |
| Selected lobby title identifies the loaded map | Require matching loaded/selected FileId and SaveId plus current-world ownership. |
| `Takedown.TeamWipe` always identifies Takedown | Hangman/Arena Royale can use that same outcome reason. |
| Team order or color identifies the winner | Join outcome Team_N to actual native team ID N. |
| Outcome points are named combat totals | Read actual labeled scoreboard cells; score semantics are mode-specific. |
| The replicated stat container is complete | The observed minimal container exposes a subset; the full contextual map is separate and host-dependent. |
| Entries with the same stat tag can be summed | Context is part of the native key and can represent overlapping scopes. |
| A timestamp without an offset is UTC | The game log timezone remains unverified. |
| A populated career widget proves original career data exists | A mod can populate widgets from its own file; UI values require provenance. |

## Open questions

- Broader weapon, round/life-reset and mode coverage for the seven initially verified counters. Controlled Cadence and successful-portal trials no longer remain unverified; assist event-by-event validation is still limited.
- Broader native-kills coverage beyond the verified Gun Game omitted-column case. A fresh Abyss trial matched 25 kills across 25 weapon contexts; other variants, round/life resets and unreliable displayed values remain open.
- A cumulative portal-traversal source. The attempted native teleport hook caused repeatable access violations and is not a verified read method.
- Exact Royale placement, revives, chests looted, general portal kills, positive teabag-count verification, broader MVP mode/reset semantics, active gameplay duration and native definition-only counters. See the [complete planned match-source inventory](statistic-catalog.md#match-source-inventory).
- Splitball objective-column semantics, uninspected scoreboard layouts and localization differences.
- Custom-map identification when imported FileIds/SaveIds are names rather than UUIDs.
- Game log timezone and authoritative relationships among match start/end times, native timers and capture time.
- Internal World.cf1047/prefab serialization, complete manifest enum domains, perk/attachment slot mappings and undocumented option behavior.
- Uninspected classes, unreflected members, missing declaring-owner metadata and other executable builds.

New findings should record the game build, native path/type, source evidence, authority/phase requirements, units, missing-data behavior and verification method. Known metadata must remain distinguishable from verified gameplay meaning.
