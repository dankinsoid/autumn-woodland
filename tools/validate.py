from pathlib import Path
import json
import struct
import zipfile

root = Path(__file__).resolve().parent.parent
content = root / 'autumn-woodland' / 'Content'

def png_size(path):
    data = path.read_bytes()[:24]
    if len(data) != 24 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[12:16] != b'IHDR':
        raise ValueError(f'Invalid PNG: {path}')
    return struct.unpack('>II', data[16:24])

mod = json.loads((root / 'autumn-woodland' / 'mod.json').read_text())
for field in ('terrains', 'objects', 'roads'):
    for path in mod[field]:
        json.loads((content / path).read_text())
objects = json.loads((content / 'config/objects.json').read_text())
count = 0
for entry in objects.values():
    for subtype in entry['types'].values():
        for name, template in subtype.get('templates', {}).items():
            animation = template['animation']
            frames = json.loads((content / 'Sprites' / f'{animation}.json').read_text())
            mask = template['mask']
            if not mask or not all(len(row) == len(mask[0]) for row in mask):
                raise ValueError(f'Invalid mask for {name}')
            image = content / 'Sprites' / f'{animation}.png'
            size = png_size(image)
            if size != (32 * len(mask[0]), 32 * len(mask)):
                raise ValueError(f'Image and mask dimensions differ for {name}')
            if not frames.get('sequences'):
                raise ValueError(f'No animation frames for {name}')
            for scale in (2, 4):
                image_hd = content / f'Sprites{scale}x' / f'{animation}.png'
                if name.startswith('collection-') and not image_hd.exists():
                    raise ValueError(f'Missing {scale}x image for {name}')
                if image_hd.exists() and png_size(image_hd) != tuple(x * scale for x in size):
                    raise ValueError(f'Invalid {scale}x dimensions for {name}')
            count += 1
for group, expected in (('terrain', 79), ('road', 17)):
    animation = json.loads((content / 'Sprites/autumn' / f'{group}.json').read_text())
    frames = animation['sequences'][0]['frames']
    if len(frames) != expected:
        raise ValueError(f'Expected {expected} {group} frames, found {len(frames)}')
    for frame in frames:
        png_size(content / 'Sprites/autumn' / group / frame)
map_file = root / 'examples/Autumn Woodland Complete Test.vmap'
with zipfile.ZipFile(map_file) as archive:
    if archive.testzip():
        raise ValueError('Corrupt test map')
    for file in ('header.json', 'surface_terrain.json', 'objects.json'):
        json.loads(archive.read(file))
review = root / 'examples/Autumn Tree Collection Review.vmap'
with zipfile.ZipFile(review) as archive:
    if archive.testzip():
        raise ValueError('Corrupt tree collection review map')
    placed = json.loads(archive.read('objects.json'))
    available = objects['autumnTrees']['types']['trees']['templates']
    occupied = set()
    seen = set()
    for obj in placed:
        if obj.get('type') != 'autumn-woodland:autumnTrees':
            continue
        template = obj['template']
        name = template['animation'].rsplit('/', 1)[-1]
        if name not in available or template['mask'] != available[name]['mask']:
            raise ValueError(f'Invalid review map template: {name}')
        seen.add(name)
        mask = template['mask']
        for row, line in enumerate(mask):
            for col, cell in enumerate(line):
                if cell == 'B':
                    pos = (obj['x'] - len(line) + 1 + col, obj['y'] - len(mask) + 1 + row)
                    if pos in occupied:
                        raise ValueError(f'Overlapping review map obstacles: {name} at {pos}')
                    occupied.add(pos)
    expected = {name for name in available if name.startswith('collection-')}
    if seen != expected:
        raise ValueError(f'Review map collection mismatch: {seen ^ expected}')
    required_burgundy = {
        'collection-single-burgundy-a',
        'collection-single-burgundy-b',
        'collection-single-burgundy-c',
        'collection-small-burgundy',
    }
    if not required_burgundy <= seen:
        raise ValueError(f'Missing burgundy review variants: {required_burgundy - seen}')
leaves = objects['autumnFallenLeaves']
if leaves['handler'] != 'generic':
    raise ValueError('Fallen leaves must not apply terrain effects')
leaf_templates = leaves['types']['leaves']['templates']
if len(leaf_templates) != 6:
    raise ValueError('Expected six fallen-leaf variants')
for name, template in leaf_templates.items():
    if template['mask'] != ['VV', 'VV'] or template['zIndex'] != 100:
        raise ValueError(f'Invalid passability or draw priority for {name}')
    for scale in (2, 4):
        path = content / f'Sprites{scale}x' / f'{template["animation"]}.png'
        if png_size(path) != (64 * scale, 64 * scale):
            raise ValueError(f'Invalid leaf image size: {path}')
with zipfile.ZipFile(review) as archive:
    placed = json.loads(archive.read('objects.json'))
    terrain = json.loads(archive.read('surface_terrain.json'))
    patches = [obj for obj in placed if obj.get('type') == 'autumn-woodland:autumnFallenLeaves']
    if len(patches) != 12:
        raise ValueError('The review map must include 12 fallen-leaf patches')
    for patch in patches:
        template = patch['template']
        name = template['animation'].rsplit('/', 1)[-1]
        if name not in leaf_templates or template['mask'] != ['VV', 'VV'] or template['zIndex'] != 100:
            raise ValueError(f'Invalid fallen-leaf object on review map: {name}')
    on_road = [obj for obj in patches if 'al12_' in terrain[obj['y']][obj['x']]]
    if len(on_road) < 6:
        raise ValueError('The review map must include all six leaf variants on a road')
    if any(y == 25 and 'al12_' in terrain[y][x] for x, y in occupied):
        raise ValueError('A tree blocks the leaf-review road')
    under_tree = 0
    for patch in patches:
        cells = {(patch['x'] - 1 + x, patch['y'] - 1 + y) for x in range(2) for y in range(2)}
        under_tree += bool(cells & occupied)
    if under_tree < 6:
        raise ValueError('The review map must place leaves beneath at least six trees')
print(f'Validated {count} object templates, terrain, road, passable leaves and both test maps.')
