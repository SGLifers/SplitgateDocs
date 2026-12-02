# Gamemodes and loadouts

Custom modes store a variant asset identifier and contextual option objects inside `payload.json`. [Archive/configuration code](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Configuration.cs), [game-saved payload examples](https://github.com/SGLifers/SGL/tree/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Data/Bases) and [file-format research](https://github.com/Splitgate-Architects/Splitgate-Research/tree/88e1d7b9160ba76834bf9757730bbe0d68a1258c) provide source evidence.

## Archive and payload

A saved CustomModes `.bin` begins with **`01`**, followed by a ZIP archive containing UTF-8 `payload.json`. Read the ZIP starting at byte 1; do not decode the whole `.bin` as JSON. See [container inspection](cloud-saves-and-maps.md#read-only-inspection).

Observed root structure, using a synthetic context key:

```json
{
  "Version": 1,
  "Variant": "PortalWarsGameVariant:GV_Deathmatch_Team_1round_Default",
  "Options": {
    "CustomName": "Example mode",
    "OptionMap": {
      "00000000000000000000000000000001": {
        "Options": {
          "/Script/GameFramework1047.GF1047GameOptions_Damage": {
            "Version": 0,
            "DefaultMaxHealth": {"defaultValue": 100, "overrides": {}}
          }
        }
      }
    }
  }
}
```

This intentionally partial example illustrates structure, not a playable replacement for a full base template.

| Member | Meaning |
| --- | --- |
| Root `Version` | Payload format version, observed 1. |
| `Variant` | Native primary-asset identifier, e.g. `PortalWarsGameVariant:GV_KOTH_Team_Default`; not a `/Script` class path. |
| `Options.CustomName` | Custom display name; no player identity meaning. |
| `Options.OptionMap` | Context dictionary indexed by 32-hex-character IDs. Context IDs select rules/phases; they are not account IDs. |
| Context `InheritsFrom` | Optional parent context key in the same dictionary. |
| Context `Options` | Native option objects keyed by `/Script/<Module>.<Class>`. |
| Option `Version` | Per-option serialization version, commonly 0 in the inspected saves; distinct from root Version. |
| Wrapped property `defaultValue` | Selected base value for that native setting; not necessarily the game's unmodified global default. |
| Wrapped property `overrides` | Additional native overrides, preserved even when empty. Do not erase or flatten unfamiliar override keys. |
| Direct scalar property | Some options store a boolean/number/enum directly rather than using a wrapper. Read the actual shape. |

The [72-class / 272-property inventory](game-options.md) includes observed serialized shapes and the bases in which each property occurs. Presence is not proof of menu exposure or runtime support in every mode. An absent option component must not be synthesized merely because another preset uses it.

## Rule inheritance and UI limits

Follow the selected context's `InheritsFrom` chain, checking that keys exist and rejecting cycles. Global-only options can live in another root context. The two playable rule tabs are **Standard Rules** and **Tiebreaker**; other inherited contexts may represent round states. Do not assume the first dictionary entry is Standard Rules or that every child is a playable phase. The per-preset inventory records the observed standard/tiebreaker context IDs.

Read wrapped values through `defaultValue`; preserve `overrides` and unknown fields. Editing a phase must preserve the other playable phase and unrelated components. Whether a property is shared/global depends on the saved structure. `GameMode.GameScoreLimit` and `ScoreLimit.ScoreLimit` are distinct fields, despite similar UI descriptions.

The [180-entry mapping table](setting-mappings.md) connects recorded labels to exact native option/property names. Its [per-base JSON](../../data/native/settings-audit.json) records visible settings by category and phase. A field exposed in one mode can be absent from another mode's menu. UI min/max values are demonstrated slider endpoints; **they do not establish engine limits**. Selected saved values are not automatically defaults. For example, SWAT templates save precision damage 10000 while the inspected slider displays 2.5; this is evidence of different save/UI representations, not proof that every arbitrary multiplier behaves as expected.

The preserved [115-setting video reference](../settings/advanced-settings.md) provides original descriptions and frame evidence. The mode-specific inventory also covers objective options, Bots, Spawning and visibility in each preset.

## Starting loadouts

Option class:

```text
/Script/PortalWarsCore.PortalWarsGameOptions_FactionSelection
```

Observed nesting:

```text
CustomLoadouts
  .customLoadouts
    .None
      .customLoadouts[]
        .selectedItems
        .randomItemTags
        .randomWeaponAttachmentSlots
```

`selectedItems` maps native slot tags to `LoadoutItem:<32-hex ID>`:

| Slot tag | Use |
| --- | --- |
| `LoadoutSlot.CustomWeapon.01.Weapon` | First weapon |
| `LoadoutSlot.CustomWeapon.02.Weapon` | Second weapon |
| `LoadoutSlot.CustomEquipment` | Equipment |

For example, `LoadoutItem:093CD5E84AFB38B00866688E0B862460` is the unarmed/Fists item, not a player GUID. `bAllowLoadoutChangesDuringGameplay` is a separate native toggle. The `None` key is an observed faction bucket; it should not be generalized into an assertion that no other faction buckets exist.

The [73-item reference](loadout-items.md) lists weapon, equipment, perk, powerup and other asset identifiers. A listed ID does not prove it is valid in every slot. `randomWeaponAttachmentSlots` being present does not establish a complete attachment-ID list or its runtime behavior. Preserve unfamiliar data rather than inventing mappings.

Infinite reserves and weapon drops are separate native settings. Their presence does not establish automatic coupling. Likewise, equipment cooldown, outgoing damage, melee/precision modifiers and friendly fire are distinct properties; a serialized value alone does not establish relationships such as teammate damage scaling.

## Preserving a native save

Use a game-saved preset to identify the required option components and inheritance structure. Preserve unknown fields, contexts and per-property overrides. A JSON document wrapped in a third-party recipe or sharing envelope is not itself a native payload; the native root is `Version`, `Variant` and `Options`.

The manifest registers the archive and revision. Close the game and back up the index and referenced saves before changing them, because the running game can overwrite its saved state. The [inspection example](cloud-saves-and-maps.md#read-only-inspection) performs no write or installation.
