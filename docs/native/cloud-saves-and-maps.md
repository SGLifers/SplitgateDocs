# Cloud saves, maps and prefab archives

Windows default root:

```text
%LOCALAPPDATA%\PortalWars2\Saved\Cloud\CloudSave
```

This local “CloudSave” directory is native game storage. It is not SGL's AWS sharing/statistics storage. The installation folder under Steam is a separate location used for game binaries and UE4SS mods.

## Manifest and revision identity

`CloudSaveManifest.json` indexes content under `Files`. Its useful structure is implemented by [GameStore.cs](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/GameStore.cs) and [GameStore.Maps.cs](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/GameStore.Maps.cs):

| Path | Read shape | Meaning |
| --- | --- | --- |
| `Files[]` | Array of objects | Registered content; a `.bin` on disk alone may not be visible in game. |
| File `FileId` | String | Logical content identity, commonly UUID for native saves; imported community IDs may be names. |
| File `FileName` | String | Display name; maps use this native label. |
| File `ContentType` | String | Observed `CustomModes`, `MapCreator`, `MapCreatorPrefab`; preserve unknown types. |
| File `OwnerId` | String | Native owner/account material; do not publish real values or copy another player's ownership record. |
| File `AuthorDisplayName` | String | Attribution text; not verified Discord identity. |
| File `CreatedAt` | Timestamp string | File metadata, distinct from match times. |
| File `Saves[]` | Array of revisions | Do not assume array order alone means latest. |
| Save `SaveId` | String | Revision identity; distinct from FileId. |
| Save `RelativePath` | String | Resolve relative to this CloudSave root; reject rooted/traversing paths. |
| Save `SaveType` | String | Observed `Manual`; not a complete native enum list. |
| Save `CreatedAt` | Timestamp string | Revision ordering metadata. SGL orders known ISO-like strings descending; unfamiliar/missing timestamps require care. |

Typical native paths:

```text
CloudSaveManifest.json
CustomModes/<FileId>/<SaveId>.bin
MapCreator/<FileId>/<SaveId>.bin
MapCreatorPrefab/<FileId>/<SaveId>.bin
```

Keep the index and every referenced revision consistent. Readers should detect concurrent manifest/archive changes. SGL hashes the index and referenced archives before acting and rechecks them before replacement; its JSON reader detects text encoding/BOM. Do not rewrite a live index while the game can overwrite it.

## Containers and members

| Content | Observed start bytes | Recognized members | What remains opaque |
| --- | --- | --- | --- |
| Custom mode | `01 50 4B 03 04` | ZIP at offset 1; `payload.json` | Unknown future payload options/versions |
| Map | `50 4B 03 04` | `World.cf1047`, `Screenshot.jpg`; some distributed archives have `info.json` | Internal World.cf1047 serialization is not decoded by SGL |
| Prefab | `50 4B 03 04` | `Prefab.cf1047_prefab`, `Screenshot.jpg` | Internal prefab serialization is not decoded by SGL |

The [upstream hex samples](https://github.com/Splitgate-Architects/Splitgate-Research/tree/88e1d7b9160ba76834bf9757730bbe0d68a1258c/CloudSave) show the mode prefix directly. Their headers also show different general-purpose flags between samples. The upstream README's broad “standard ZIP / flag 0” description must not erase the prefix or imply every archive has identical flags, timestamps, ZIP64 behavior or compression parameters. Use a real ZIP reader after recognizing the container.

[Maps.Inspect](https://github.com/SGLifers/SGL/blob/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/src/SGL.Core/Maps.cs) requires a nonempty `World.cf1047` for a map. A prefab archive is not a map. Optional distributed `info.json` supplies `name` and `author`; its presence is not guaranteed, and it is not used as the authoritative loaded-world title. Installed preview images can be read from `Screenshot.jpg` without extracting/altering the world data. Verify image format/dimensions before displaying untrusted archives.

SGL's reader protections include 128,000,000 compressed map bytes, 1,024 ZIP entries, 1,000,000,000 declared expanded bytes, safe/unique entry names and at most 65,536 metadata bytes. Mode protection is 8,000,000 archive bytes and 1,048,576 payload bytes. These are application limits, not measured native engine maxima.

## Community imports and edits

[MapLoader's editing guide](https://github.com/Splitgate-Architects/Splitgate-MapLoader/blob/5824e4911868b4540c94511f858bf3d436e55415/EDITING-IMPORTED-MAPS.md) distinguishes imported originals from game-created revisions:

```text
MapCreator/example-map.bin
MapCreator/example-map/<new-SaveId>.bin
```

An imported entry can use `FileId: example-map` and a `SaveId: custom-map` marker. Saving an edit in the game can append a real revision under the same FileId. These are one logical map with several saves, not necessarily duplicate maps. The manifest display name/author is entry-level, not per revision. Deleting only an original or only an edit does not delete the other.

The [CommunityMaps catalog](https://github.com/Splitgate-Architects/Splitgate-CommunityMaps) is a distribution index with `id`, `name`, `author`, `category`, `download` and optional `image` fields consumed by SGL. It is not a native engine schema. Pairing maps with gamemodes and adding tags in SGL are also application metadata; do not insert them into World.cf1047 by assumption.

Loaded custom titles must be resolved from current-world content IDs and matching lobby metadata, not the ZIP filename or base world. See [memory map metadata](scoreboards-and-memory.md#mode-and-map-metadata), including the current UUID-only resolver limitation for imported named IDs.

## Read-only inspection

This example reads one archive, lists its members and decodes a recognized mode payload. It does not extract files, change ownership or edit the manifest. Pass an explicit path to an archive discovered through a validated manifest `RelativePath`.

```python
from io import BytesIO
from pathlib import Path, PurePosixPath
import json
import zipfile

def inspect_archive(path):
    path = Path(path)
    if not 4 <= path.stat().st_size <= 128_000_000:
        raise ValueError('Archive size outside inspection budget')
    raw = path.read_bytes()
    mode = raw.startswith(b'\x01PK\x03\x04')
    if not mode and not raw.startswith(b'PK\x03\x04'):
        raise ValueError('Unknown container')
    if mode and len(raw) > 8_000_000:
        raise ValueError('Mode archive too large')
    with zipfile.ZipFile(BytesIO(raw[1:] if mode else raw)) as z:
        entries = z.infolist()
        if len(entries) > 1024 or sum(e.file_size for e in entries) > 1_000_000_000:
            raise ValueError('Expanded archive exceeds inspection budget')
        names = [e.filename for e in entries]
        if len({n.casefold() for n in names}) != len(names):
            raise ValueError('Duplicate member')
        for n in names:
            if '\\' in n or ':' in n or n.startswith('/') or '..' in PurePosixPath(n).parts:
                raise ValueError('Unsafe member name')
        if mode:
            entry = z.getinfo('payload.json')
            if entry.file_size > 1_048_576:
                raise ValueError('Payload too large')
            return {'kind': 'mode', 'members': names,
                    'payload': json.loads(z.read(entry).decode('utf-8-sig'))}
        if 'World.cf1047' in names and z.getinfo('World.cf1047').file_size:
            return {'kind': 'map', 'members': names}
        if 'Prefab.cf1047_prefab' in names:
            return {'kind': 'prefab', 'members': names}
        return {'kind': 'unclassified_zip', 'members': names}
```

This bounded inspector is an explanatory example, not a full installer or validator for every future native format. Preserve unrecognized data. Native binary world/prefab internals, complete manifest enum domains, cloud sync behavior and the meaning of every unknown revision field remain unverified.
