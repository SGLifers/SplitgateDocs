# Sources reviewed and remaining gaps

Review date: **December 1, 2026**. Repository default-branch heads for SGL, SplitStatsInfra, SplitStatsWeb, SGL-Discord-Bot and SpinGate were checked against their remotes. References below are pinned so later updates do not silently change the documented evidence. No game, mod installation, cloud deployment, Discord message or player record was changed for this review.

## Repository review

| Repository / reviewed revision | Scope reviewed | Contribution and limits |
| --- | --- | --- |
| [SGL main `00740a9`](https://github.com/SGLifers/SGL/tree/00740a9017b0e81b5562d3c4de7d48ce0bf0944c) | StatisticsLog/Scoreboard/collection, Lua worker/scoreboard/metadata/arena, settings/base catalogs, Configuration, Modes, Maps, GameStore and runtime dependencies | Primary current extraction implementation, saved-file schemas, build gate and validation policy. |
| [SGL pilot `0301f39`](https://github.com/SGLifers/SGL/tree/0301f3949ad94af1542c06e1bc12b8f195e974af) | Native-counter C#/Lua reader and pilot notes | Separate opt-in branch. Reader tests exist; live semantics are not yet verified. Not part of main/stable statistics. |
| [SplitStatsInfra `83a4c4a`](https://github.com/SGLifers/SplitStatsInfra/tree/83a4c4a73fdd6a7f639b8541435f31c603f709d5) (private) | Metric registry, native scoreboard projection, outcome/mode/map derivation and research notes | Reviewed locally; documents application aggregation, not another native game schema. Public docs do not require access to its private data/infra. |
| [SplitStatsWeb `0d4bdfe`](https://github.com/SGLifers/SplitStatsWeb/tree/0d4bdfe78274509c44e1eb5812cace0628238ef7) | Leaderboard/model stat and medal catalogs, archive adapters | Display labels and external historical/manual datasets. Frontend options are not proof of native extraction availability. |
| [SGL-Discord-Bot `c4b5990`](https://github.com/SGLifers/SGL-Discord-Bot/tree/c4b5990d04ba6c80db5f518afa737bf3224d2271) | Hosting/command architecture and stat-adapter boundaries | User-submitted lobby map/mode text and Discord accounts are not memory evidence. No independent game stat extractor. |
| [SpinGate `11a8563`](https://github.com/djcowchaser/SpinGate/tree/11a8563f9b14080f654ddc0db76e2dbd3ceb0ce4) | Mode compiler, templates/catalog/schema and installer format | Earlier native payload adapter. Its 41 editor fields are a subset, not the current game's full menu. |
| [SplitStats `3ead762`](https://github.com/SGLifers/SplitStats/tree/3ead7628fd070d10dc2b64f14e451956434f6e65) | LOG_DATA reference and parser/schema source | Legacy log + screenshot collection. Older UTC assumptions, roster replacement and mode heuristics do not override newer verified evidence. |
| [SplitStatsScoreboardReader `fd66b9c`](https://github.com/SGLifers/SplitStatsScoreboardReader/tree/fd66b9c50560960d8c20b067a84e54764678d433) | Published README, image contract and reader architecture | OCR extracts visible image fields, not native memory. Local ahead-of-main work was excluded from the published-source claim. |
| [Splitgate-Research `88e1d7b`](https://github.com/Splitgate-Architects/Splitgate-Research/tree/88e1d7b9160ba76834bf9757730bbe0d68a1258c) | README, native payload samples, hex headers and loadout GUIDs | Confirms archive members/item IDs. Mode prefix and differing ZIP flags need the more precise header evidence, not a blanket ZIP assumption. World/prefab internals remain opaque. |
| [Splitgate-MapLoader `5824e49`](https://github.com/Splitgate-Architects/Splitgate-MapLoader/tree/5824e4911868b4540c94511f858bf3d436e55415) | README/edit-history guide and v3.1 English importer | Confirms flat imports, `custom-map` marker, manifest registration and coexistence with edited native revisions. SGL's reader protections are separate. |
| [Splitgate-Mods `c425739`](https://github.com/Splitgate-Architects/Splitgate-Mods/tree/c425739a49f46d4d07dfe719ce6a729b12a854c9) | Mod-development/runtime configuration, shared core, BetterUI tracker/career UI and HostDiagnostics; related Lua read paths | Additional native candidate structures. Heuristic/mod-owned counters are not native totals, and upstream latest is not SGL's pinned runtime package. |
| [RE-UE4SS `682a75f`](https://github.com/Splitgate-Architects/RE-UE4SS/tree/682a75f103a61f4a5a8d396b9c2b43c8c1958c51) | README and relevant UObject/FName/TArray/TMap/iteration/game-thread API documentation | Runtime inspection APIs; not a complete Splitgate SDK or proof all functions work in the deployed binary. |
| [CommunityMaps `a4837db`](https://github.com/Splitgate-Architects/Splitgate-CommunityMaps/tree/a4837db471da89b91265d6b119976576d5eface3) | Catalog boundary consumed by SGL; revision identified | External distribution index. Catalog/archive metadata is distinct from loaded-match map identity; not a review of every distributed map binary. |
| [SplitgateDocs original `2a7eba0`](https://github.com/SGLifers/SplitgateDocs/tree/2a7eba0f8a8550f1d456fe7d15963a29a3c57509) | 115-setting video transcription, JSON and frame references | Preserved unchanged as historical menu evidence. Newer mode-specific inventories are separate. |

Earlier SGL design notes also cite a SplitgateHost review. Those citations are historical/indirect evidence in this review, not a claim of a new complete audit of that repository. Older “access unavailable” notes in SGL are historical; the legacy repositories above were readable locally for this review.

## Local evidence retained as sanitized metadata

Bounded local discovery passes from November 28 through December 1 supplied the reflected-type inventory. A strict allowlist retained only native class/struct names, property classes/struct/inner metadata, selected offsets and function parameter signatures. Compiled-string inspection supplied definition-only tag names. Original logs, binary memory dumps, FName indices, live addresses, player values and account identifiers are not redistributed.

The reflection inventory is a discovery snapshot, not a generated complete SDK. Some field lists include inherited members; selected function enumeration is incomplete. Declaring-owner/type-width information absent from evidence remains absent. Native option JSON shapes likewise do not establish all C++ declarations.

## Corrections to avoid propagating

| Older or tempting assumption | Documented interpretation |
| --- | --- |
| Every `.bin` starts with ZIP `PK` | Saved modes have an observed leading `01` byte; maps/prefabs in the examined samples start at `PK`. |
| World path identifies any map | Custom maps can share Wet Ocean; Arena Royale parent worlds differ from selected zones. |
| Selected lobby/spinner map is the loaded map | Require loaded FileId/SaveId agreement and current-world evidence. |
| A `Takedown.TeamWipe` reason always means Takedown | Explicit Hangman identifies Arena Royale despite that shared reason. |
| Team order/color identifies winner | Join outcome Team_N to native game team ID; never use display group order. |
| Outcome points are per-player combat totals | Read the actual labeled native scoreboard cells. |
| ReplicatedStatsContainer is the complete stat store | Observed minimal replication has a subset; the contextual full map is separate and host-dependent. |
| Full-map entries can be summed by tag | Context participates in the key; duplicate/overlapping scopes remain unresolved. |
| Old screenshot/intake timestamp rules establish UTC | Current SGL keeps game clock unverified; receipt/capture UTC is separate. |
| BetterUI career screen is the original career database | The mod fills it from its own local JSON. |
| Historical top-100 stat availability means live support | Archives, manual ranked data and live game extraction have different provenance. |
| An API/frontend metric name means it is collected | Score/MVP/accuracy and other names may exist without a native projection or verification. |

## Remaining questions

- Controlled context/reset/unit verification for the seven deferred native-counter candidates. No public projection or backfill is justified yet.
- A stable cumulative portal traversal source; the attempted native teleport hook crashed twice and remains disabled.
- Exact Royale placement, revives, MVP semantics and other native definition-only counters.
- Displayed Score projection, Splitball-specific objective semantics, other language/column formats and layouts not yet inspected.
- Full custom-map identifiers outside the current nonzero UUID resolver, including named imported FileIds/`custom-map` revisions; no guessing from base worlds or filenames.
- Late-start collection without earlier map-load context. Current nonempty-log-map upload gate can prevent otherwise valid local native evidence from uploading. No in-progress recovery was added.
- Verified game log timezone, authoritative native start/end duration and clock relationships.
- Internal World.cf1047 / prefab serialization, complete native manifest enum domains, attachment/perk slot mappings and unsupported native option behavior.
- Uninspected engine/game types, unreflected members, missing declaring-owner metadata and new executable builds.

Documentation coverage is complete for the evidence inventories included here; engine coverage and gameplay semantics are intentionally not claimed complete. Future discoveries should add build, source, type/path, lifecycle/authority requirements, units, missing-data behavior and the verification method before becoming public metrics.
