# Runtime and reflection

## Build identity

The current validated SGL upload profile is pinned to the Windows x64 `PortalWars2-Win64-Shipping.exe` for **3.1-643074 / PortalWars2-CL-643074**:

```text
SHA-256 619E4753E2F68C721764A19AFE61B01DAEE723BEAA946EF94EC6BB4E0C7C5747
```

See [StatisticsScoreboard.VerifiedGameBuild](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/StatisticsScoreboard.cs). This is a game executable hash, not an SGL release hash or UE4SS DLL hash. Different executables/updates require fresh verification, not removal of the build check.

The upstream mod-development guide identifies the customized engine as **UE 5.5.4**; local runtime evidence identifies UE 5.5. Do not apply stock UE layout assumptions to this game. The stable SGL runtime dependency is pinned separately in [Mods.cs](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Mods.cs): UE4SS 4.0.0 plus a checked Splitgate bootstrap/patcher. The latest upstream source reviewed here is not automatically the same binary/configuration as that pinned dependency.

## Native object model

| Structure | How to inspect | Interpretation |
| --- | --- | --- |
| UObject instance | `IsValid()`, `GetClass()`, `GetOuter()`, `GetWorld()`, `GetFullName()` | Validate live identity and world before following references. Resident objects can be stale or defaults. |
| UClass / UScriptStruct | `StaticFindObject('/Script/Module.Type')`, `ForEachProperty`, `GetSuperStruct()` | Discover reflected fields and inheritance; not every C++ member is reflected. |
| UFunction | `ForEachFunction`, then parameter `ForEachProperty` | A signature's presence does not prove calling or hooking it is safe. |
| FProperty | `GetFName()`, `GetClass()`, `GetOffset_Internal()` | Read name, property class and build-specific field offset; inspect struct/array inner metadata where exposed. |
| FString / FText / FName | Use the supported wrapper's `ToString()` | Do not interpret each as a raw pointer to UTF-8. FText is localized display data. |
| GameplayTag | Read `.TagName` as FName/text | Named gameplay identifier; tag names alone do not establish reset scope. |
| TArray | `GetArrayNum()` and `ForEach`, element `get()` | Validate count and pointer ownership. Arrays are not Lua tables. |
| Reflected TMap | Supported `ForEach` with key/value wrappers | Prefer reflected iteration when available; native unreflected maps need independently validated layouts. |

Relevant [UE4SS API source](https://github.com/Splitgate-Architects/RE-UE4SS/tree/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api) covers [UObject](https://github.com/Splitgate-Architects/RE-UE4SS/blob/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api/classes/uobject.md), [FName](https://github.com/Splitgate-Architects/RE-UE4SS/blob/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api/classes/fname.md), [TArray](https://github.com/Splitgate-Architects/RE-UE4SS/blob/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api/classes/tarray.md) and [TMap](https://github.com/Splitgate-Architects/RE-UE4SS/blob/682a75f103a61f4a5a8d396b9c2b43c8c1958c51/docs/lua-api/classes/tmap.md). The fork's API documentation does not certify every method against SGL's pinned binary.

## Bounded read examples

Run inspection inside an already compatible UE4SS runtime on the game thread. This minimal metadata example enumerates one class and its ancestors without calling game functions or writing properties:

```lua
ExecuteInGameThread(function()
    local cls = StaticFindObject('/Script/PortalWarsUI.PortalWarsUIPlayerInGameStatsViewModel')
    local depth = 0
    while cls and cls:IsValid() and depth < 8 do
        cls:ForEachProperty(function(p)
            print(p:GetFName():ToString(), p:GetClass():GetFName():ToString())
        end)
        cls = cls:GetSuperStruct()
        depth = depth + 1
    end
end)
```

Given an **already validated current-world PlayerState**, read minimal stat entries defensively:

```lua
-- Wrap at the caller so absent properties remain unavailable.
local ok, reason = pcall(function()
    local items = ps.ReplicatedStatsContainer.Items
    assert(items:GetArrayNum() <= 256, 'Unexpected entry count')
    items:ForEach(function(_, element)
        local entry = element:get()
        print(entry.ID.TagName:ToString(), entry.Value)
    end)
end)
-- A failed read does not supply a zero or a final-match total.
```

The 256-entry bound is illustrative. These examples are not complete collectors or a reason to invoke diagnostic commands on an active community match. The production [worker](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/mods/SGLStatsPoC/Scripts/worker.lua) additionally validates the active world, phase and response boundary. `pcall` catches Lua-level failures; it cannot guarantee recovery from native access violations.

## Customized layouts

[MemberVariableLayout.ini](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/MemberVariableLayout.ini), [VTableLayout.ini](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/ue4ss/VTableLayout.ini) and the [upstream development guide](https://github.com/Splitgate-Architects/Splitgate-Mods/blob/c425739a49f46d4d07dfe719ce6a729b12a854c9/docs/Mod-Development.md) record reordered object/field layouts, permuted cast flags, a custom ProcessEvent convention and object-iteration changes. Calling ProcessEvent through a guessed stock vtable is not a supported read method.

Important configured offsets (hexadecimal):

| Type | Members |
| --- | --- |
| UObjectBase, size `0x30` | InternalIndex `0x08`; NamePrivate `0x10`; ObjectFlags `0x18`; OuterPrivate `0x20`; ClassPrivate `0x28` |
| UStruct, size `0xC8` | SuperStruct `0x48`; PropertiesSize `0x5C`; Children `0x78`; PropertyLink `0x90`; ChildProperties `0x98` |
| FField, size `0x30` | ClassPrivate `0x08`; Owner `0x10`; Next `0x18`; NamePrivate `0x20`; FlagsPrivate `0x28` |
| FProperty, size `0x78` | ArrayDim `0x34`; ElementSize `0x38`; PropertyFlags `0x40`; RepIndex `0x48`; Offset_Internal `0x4C` |
| FStructProperty | Struct `0x78` |
| FArrayProperty | ArrayFlags `0x78`; Inner `0x80` |
| FMapProperty, size `0xA8` | KeyProp `0x78`; ValueProp `0x80`; MapLayout `0x88`; MapFlags `0xA0` |

All 25 configured engine types and their offsets are included in [reflected-types.json](../../data/native/reflected-types.json). They are marked `upstream_configured`; that is weaker than reproducing every field with a live read. The pilot additionally verifies the particular object/map metadata it uses. `UEP_TotalSize` in the upstream configuration denotes a size, not a member location.

FName comparison indices and number components are runtime-specific. Resolve existing names with explicit `EFindName.FNAME_Find`, preserve the number when checking identity, and never publish indices as persistent identifiers. For raw memory, reject unrecognized executables/layout anchors rather than following guessed pointers. See [the experimental sparse-map reader](experimental-counters.md).

## Reflection inventory limits

The [151-type inventory](reflected-types.md) comes from bounded discovery of game-native `/Script` classes/structs. It retains only class/type names, property metadata, selected offsets and function parameter metadata. Instance names/addresses, world addresses, runtime FName indices and player values were removed by an allowlist extraction.

The snapshot includes inherited members without proving each declaring owner, and some types were found in several passes. Empty field lists mean no captured fields, not proof that the type is empty. Not all UFunctions were enumerated. Blueprint assets and the rest of the engine/game SDK remain outside this inventory. A metadata-only field is not a verified final statistic.
