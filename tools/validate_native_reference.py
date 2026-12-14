"""Validate native reference structure, generated pages, links and archive example."""
import ast
import json
from pathlib import Path
import re
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit
from io import BytesIO
import zipfile

from render_native_indexes import ROOT, render


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def unique(rows, key, context):
    values = [r[key] for r in rows]
    require(len(values) == len(set(values)), 'Duplicate ' + context)


def pairs(rows):
    result = {}
    for key, value in rows:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


datasets = {}
for path in sorted((ROOT / 'data/native').glob('*.json')):
    data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=pairs)
    expected_version = 3 if path.stem == 'statistics' else 2
    require(data['schemaVersion'] == expected_version and data['gameBuild'] == '3.1-643074', 'Unexpected version/build')
    datasets[path.stem] = data
require(len(datasets) == 6, 'Unexpected inventory set')

bases = datasets['base-modes']['bases']
require(len(bases) == 88, 'Base inventory count changed; review descriptions')
unique(bases, 'variant', 'native variant')
base_ids = {b['variant'] for b in bases}
for base in bases:
    require(base['variant'].startswith('PortalWarsGameVariant:'), 'Invalid native variant')
    require(re.fullmatch('[0-9a-f]{64}', base['sha256']), 'Invalid template checksum')
    require('/00740a9017b0e81b5562d3c4de7d48ce0bf0944c/' in base['payloadSource'], 'Unpinned payload source')

options = datasets['game-options']['options']
require(len(options) == 72 and sum(len(o['properties']) for o in options) == 272, 'Option inventory count changed')
unique(options, 'name', 'option type')
properties = {}
for option in options:
    require(option['name'].startswith('/Script/'), 'Invalid option class')
    require(set(option['bases']) <= base_ids, 'Unknown option base')
    unique(option['properties'], 'name', 'serialized property')
    for prop in option['properties']:
        require(prop['shapes'] and set(prop['bases']) <= set(option['bases']), 'Invalid property membership')
        properties[(option['name'], prop['name'])] = prop

fields = datasets['settings-audit']['fields']
require(len(fields) == 180, 'Setting inventory count changed')
unique(fields, 'reference', 'documentation setting reference')
field_ids = {f['reference'] for f in fields}
for field in fields:
    require((field['option'], field['property']) in properties, 'Setting property absent from native templates: ' + field['property'])
    require(type(field['wrapped']) is bool, 'Invalid wrapper flag')
    if field['wrapped']:
        shapes = properties[(field['option'], field['property'])]['shapes']
        require(any(isinstance(s, dict) and 'defaultValue' in s for s in shapes), 'Wrapped shape not observed')
profiles = datasets['settings-audit']['perBase']
require(len(profiles) == 88 and {p['variant'] for p in profiles} == base_ids, 'Per-base audit mismatch')
for profile in profiles:
    require(set(profile['tabs']) == {'Standard Rules', 'Tiebreaker'}, 'Missing playable rule phase')
    for categories in profile['tabs'].values():
        for controls in categories.values():
            require(set(controls) <= field_ids, 'Unknown visible setting')

reflected = datasets['reflected-types']
require(len(reflected['classes']) == 151 and len(reflected['engineLayouts']) == 25, 'Reflection counts changed')
unique(reflected['classes'], 'name', 'reflected type')
for cls in reflected['classes']:
    require(re.fullmatch(r'(Class|ScriptStruct) /Script/(GameFramework1047|PortalWars\w*|AIFramework1047)\.\w+', cls['name']), 'Non-native/instance name in type inventory')
    require(set(cls) == {'name', 'fields', 'methods'}, 'Unexpected reflection payload')
    for field in cls['fields']:
        require(set(field) <= {'name','type','struct','innerType','offset'}, 'Runtime/private field metadata leaked')
        if 'offset' in field:
            require(type(field['offset']) is int and 0 <= field['offset'] < 1_000_000, 'Invalid property offset')
    for method in cls['methods']:
        require(set(method) == {'name','parameters'} and method['name'].startswith('Function /Script/'), 'Unexpected method payload')
        for param in method['parameters']:
            require(set(param) <= {'name','type','struct','innerType'}, 'Unexpected parameter metadata')

items = datasets['loadout-items']['items']
unique(items, 'id', 'loadout item')
require(len(items) == 73, 'Item count changed')
for item in items:
    require(re.fullmatch('[0-9A-F]{32}', item['id']), 'Invalid native item ID')

stats = datasets['statistics']
unique(stats['statistics'], 'reference', 'documentation statistic reference')
unique(stats['medalCodes'], 'code', 'medal code')
require(len(stats['statistics']) == 44 and len(stats['medalCodes']) == 33 and len(stats['compiledGameplayStatTags']) == 32, 'Statistic counts changed')
require(len(stats['researchGameplayStatTagNames']) == 48 and len(set(stats['researchGameplayStatTagNames'])) == 48, 'Research-tag inventory changed')
require(set(stats['compiledGameplayStatTags']) <= set(stats['researchGameplayStatTagNames']), 'Compiled tags missing from union')
require(all(s['nativeName'] in stats['researchGameplayStatTagNames'] for s in stats['statistics'] if 'nativeName' in s), 'Native statistic missing from tag union')
counts = [s for s in stats['statistics'] if s['source'] == 'full_native_stat_store']
require(len(counts) == 15 and sum(s['collectionStatus'] == 'implemented' for s in counts) == 12 and all(s['unit'] == 'count' for s in counts), 'Verified counter coverage changed')
require(sum(s['status'] == 'controlled_verification' for s in counts) == 7, 'Controlled counter evidence changed')
require(next(s for s in counts if s['nativeName'].endswith('.Assists'))['status'] == 'observed_native_value', 'Assist evidence overstated')
require({s['nativeName'] for s in counts} == {'GameStats.Player.' + n for n in
        ('Assists','ShotsFired','Hits','PrecisionHits','Reloads','PortalsFired','PortalsPlaced','Kills','MVP.Match','MVP.Team','BestOnTeam','Teabags','QuickSwapKills')} | {'GameStats.Medal.PrecisionKill','GameStats.Medal.PortalSuicideKill'}, 'Missing native counter')
require(next(s for s in counts if s['nativeName'].endswith('.Teabags'))['collectionStatus'] == 'experimental', 'Teabag evidence overstated')
require(all(set(s) <= {'reference','label','source','status','unit','scope','scopeType','notes','nativeName','collectionStatus','evidenceSources'}
            for s in stats['statistics']), 'Unexpected statistic metadata')
require(all(s['collectionStatus'] in stats['collectionStatuses'] for s in stats['statistics']), 'Unknown collection status')
require(all(s['scopeType'] in {'player_match','player_match_context','match_event','round','match'} for s in stats['statistics']), 'Non-match statistic in inventory')
require(not {'Matches played','Royale Wins','Accuracy','Career/rank/race totals'} & {s['label'] for s in stats['statistics']}, 'Aggregate statistic reintroduced')
require(all(key in stats['sources'] for s in stats['statistics'] for key in s.get('evidenceSources', [])), 'Missing evidence source')
require(len(stats['contextDimensions']) == 9, 'Native context inventory changed')
require(sum(m['status'] == 'observed_event' for m in stats['medalCodes']) == 32, 'Medal observation count changed')
require(next(m for m in stats['medalCodes'] if m['code'] == 'MD_Defender')['status'] == 'known_code_or_label', 'Unobserved medal status changed')

for filename, content in render().items():
    require((ROOT/'docs/native'/filename).read_text(encoding='utf-8') == content, 'Generated page stale: ' + filename)

# Local Markdown links, including fragments, in all changed documentation.
pages = [ROOT/'README.md', ROOT/'data/native/README.md', *sorted((ROOT/'docs/native').glob('*.md'))]
def slugs(text):
    result = set()
    counts = {}
    for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', text, re.M):
        heading = re.sub(r'\[([^]]+)\]\([^)]*\)', r'\1', heading)
        slug = ''.join(c for c in heading.lower() if c in '-_ ' or unicodedata.category(c)[0] in 'LN').replace(' ', '-')
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(slug + (f'-{count}' if count else ''))
    return result

links = 0
for page in pages:
    content = page.read_text(encoding='utf-8')
    require(not re.search(r'[A-Za-z]:[\\/]Users[\\/]', content), 'Personal local path in public doc')
    narrative = re.sub(r'https://[^\s)"<>]+', '', content)
    require(not re.search(r'\bSGL\b|\bSpinGate\b|\bDiscord\b', narrative, re.I),
            'Application context in game documentation: ' + page.name)
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', content):
        target = target.split(' "', 1)[0].strip('<>')
        parts = urlsplit(target)
        if parts.scheme or parts.netloc:
            require(parts.scheme == 'https', 'Non-HTTPS external source')
            continue
        destination = (page.parent / unquote(parts.path)).resolve() if parts.path else page
        require(destination.is_relative_to(ROOT) and destination.exists(), f'Broken local link in {page.name}: {target}')
        if parts.fragment:
            require(unquote(parts.fragment) in slugs(destination.read_text(encoding='utf-8')), f'Broken fragment: {target}')
        links += 1

for name, data in datasets.items():
    narrative = re.sub(r'https://[^\s"<>]+', '', json.dumps(data))
    require(not re.search(r'\bSGL\b|\bSpinGate\b|\bDiscord\b|sglCategory|sgl_catalog|adapterChoices|local_pilot_only',
                          narrative, re.I), 'Application context in native dataset: ' + name)

# Execute only the explanatory function against synthetic archives, never real saves.
example = re.search(r'```python\n(.*?)\n```', (ROOT/'docs/native/cloud-saves-and-maps.md').read_text(encoding='utf-8'), re.S).group(1)
tree = ast.parse(example)
require(all(isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef)) for n in tree.body), 'Unexpected executable example')
namespace = {}
exec(compile(tree, '<archive documentation example>', 'exec'), namespace)
def archive(entries, prefix=b''):
    data = BytesIO()
    with zipfile.ZipFile(data, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in entries:
            z.writestr(name, content)
    return prefix + data.getvalue()

with tempfile.TemporaryDirectory(prefix='splitgate-docs-check-') as temporary:
    path = Path(temporary)/'synthetic.bin'
    cases = [
        (archive([('payload.json','{"Version":1,"Variant":"example","Options":{}}')], b'\x01'), 'mode'),
        (archive([('World.cf1047', b'opaque synthetic world'),('Screenshot.jpg',b'not displayed')]), 'map'),
        (archive([('Prefab.cf1047_prefab',b'opaque synthetic prefab')]), 'prefab'),
        (archive([('other.txt', b'unknown content')]), 'unclassified_zip'),
    ]
    for data, kind in cases:
        path.write_bytes(data)
        require(namespace['inspect_archive'](path)['kind'] == kind, 'Archive example misclassified synthetic input')
    for data in [b'unknown', archive([('../payload.json','{}')]), archive([('World.cf1047',b'a'),('world.cf1047',b'b')])]:
        path.write_bytes(data)
        try:
            namespace['inspect_archive'](path)
        except ValueError:
            pass
        else:
            raise AssertionError('Archive example accepted unsafe/unknown input')

print(f'Validated 6 datasets, 6 generated tables, {links} local links, native cross-references and 7 synthetic archive cases.')
