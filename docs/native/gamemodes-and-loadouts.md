# Gamemodes and loadouts

The native format is supported by [SGL's archive/configuration reader](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Configuration.cs) and the game-saved [base templates](https://github.com/SGLifers/SGL/tree/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Data/Bases). [Splitgate-Research](https://github.com/Splitgate-Architects/Splitgate-Research/tree/88e1d7b9160ba76834bf9757730bbe0d68a1258c) supplies independent example payloads and item IDs. SpinGate's earlier recipe/compiler format is an application wrapper around these native payloads.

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

Follow the selected context's `InheritsFrom` chain, checking that keys exist and rejecting cycles. Global-only options can live in another root context. The two playable rule tabs are **Standard Rules** and **Tiebreaker**; other inherited contexts may represent round states. Do not assume the first dictionary entry is Standard Rules or that every child is a playable phase. SGL's per-base audit records the exact standard/tiebreaker context IDs.

Read wrapped values through `defaultValue`; preserve `overrides` and unknown fields. Editing a phase must preserve the other playable phase and unrelated components. Whether a property is shared/global depends on the saved structure. `GameMode.GameScoreLimit` and `ScoreLimit.ScoreLimit` are distinct fields, despite similar UI descriptions.

The [180-field mapping table](setting-mappings.md) connects menu/editor labels to exact native option/property names. Its [per-base JSON](../../data/native/settings-audit.json) records visible settings by category and phase. A field exposed in one mode may be an extra in another. UI min/max values are demonstrated slider endpoints; **expanded editor limits are not engine limits**. Selected saved values are not automatically defaults. For example, SWAT templates save precision damage 10000 while the inspected slider displays 2.5; this is evidence of different save/UI representations, not proof that every arbitrary multiplier behaves as expected.

The preserved [115-setting video reference](../settings/advanced-settings.md) provides original descriptions and frame evidence. The later mode audit adds objective options, Bots, Spawning and mode-specific visibility; the inventories intentionally remain separate.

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

For example, `LoadoutItem:093CD5E84AFB38B00866688E0B862460` is the unarmed/Fists item, not a player GUID. `bAllowLoadoutChangesDuringGameplay` is a separate native toggle. The `None` key is the observed faction bucket used by the current editor; it should not be generalized into an assertion that no other faction buckets exist.

SGL supports 36 weapon selections and five equipment selections in this catalog. The [73-item combined reference](loadout-items.md) also includes upstream-only perk, powerup and other identifiers. A listed ID does not prove it can be equipped in every slot. `randomWeaponAttachmentSlots` being present does not establish an attachment ID list or a validated editor. Perks and attachment behavior remain research areas; retain existing data rather than inventing mappings.

Infinite reserves and weapon drops are independent native settings. SGL applies the product rule “infinite reserves disables drops”; this is an editor constraint, not proof of automatic engine coupling. Likewise, changing equipment cooldown, damage or friendly fire in a save does not establish all runtime relationships such as teammate damage scaling.

## Native versus application formats

`spingate-mode`, `spingate-payload`, pack wrappers, SGL local history/backup records and shared-library metadata are application formats. Their schema versions, names and checksums do not belong inside a native `payload.json` unless the native structure explicitly calls for them. See [Modes.cs](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Modes.cs) for adapter validation.

Use an actual saved base when constructing a mode, preserve native identifiers/options, and register the resulting archive through the manifest. Close the game and back up the complete index/referenced saves before any write. This documentation's inspection example performs no write or installation.
