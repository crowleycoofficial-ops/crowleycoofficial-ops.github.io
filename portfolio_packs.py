"""Read captioned portfolio packs without extracting archive paths."""
import hashlib
import json
import re
from zipfile import ZipFile

MAX_PACK = 25_000_000
MAX_EXPANDED = 100_000_000
MAX_IMAGE = 8_000_000
MAX_ENTRIES = 1000

def gallery_categories(data):
    return data['trades'] + data.get('gallery_only', [])

def load_packs(root, data):
    directory = root / 'assets' / 'portfolio'
    data['gallery_only'] = [{'slug':'painting','title':{'fr':'Peinture et arts picturaux','en':'Painting and pictorial arts'},'portfolio':[]}]
    trades = {t['slug']: t for t in gallery_categories(data)}
    if len(trades) != len(gallery_categories(data)):
        raise ValueError('Duplicate gallery category')
    seen = {a['file'] for t in trades.values() for a in t.get('portfolio', [])}
    for path in sorted(directory.glob('portfolio-*.zip')):
        if path.stat().st_size > MAX_PACK:
            raise ValueError(f'Portfolio pack too large: {path.name}')
        with ZipFile(path) as pack:
            infos = pack.infolist()
            names = [i.filename for i in infos]
            if (len(infos) > MAX_ENTRIES or len(names) != len(set(names))
                or sum(i.file_size for i in infos) > MAX_EXPANDED
                or 'manifest.json' not in names
                or pack.getinfo('manifest.json').file_size > 1_000_000):
                raise ValueError(f'Invalid portfolio archive: {path.name}')
            manifest = json.loads(pack.read('manifest.json'))
            if manifest.get('schema') != 1 or manifest.get('trade') not in trades:
                raise ValueError(f'Unsupported portfolio manifest: {path.name}')
            entries = manifest['portfolio']
            listed = [a['file'] for a in entries]
            if len(listed) != len(set(listed)) or set(names) != set(listed) | {'manifest.json'}:
                raise ValueError(f'Portfolio inventory mismatch: {path.name}')
            for a in entries:
                name = a['file']
                if not re.fullmatch(r'[a-z0-9-]+\.jpg', name) or name in seen:
                    raise ValueError(f'Invalid or repeated portfolio filename: {name}')
                if not all(isinstance(a[field][lang], str) and a[field][lang].strip()
                           for field in ('title', 'description', 'rights') for lang in ('fr', 'en')):
                    raise ValueError(f'Missing bilingual portfolio metadata: {name}')
                if not isinstance(a['credit'], str) or not a['credit'].strip():
                    raise ValueError(f'Missing photo credit: {name}')
                if not 0 < pack.getinfo(name).file_size <= MAX_IMAGE:
                    raise ValueError(f'Invalid image size: {name}')
                image = pack.read(name)
                if (not image.startswith(b'\xff\xd8') or
                    hashlib.sha256(image).hexdigest() != a['sha256']):
                    raise ValueError(f'Image integrity check failed: {name}')
                seen.add(name)
                trades[manifest['trade']].setdefault('portfolio', []).append(
                    {**a, '_pack': path.name})

def image_bytes(root, entry):
    with ZipFile(root / 'assets' / 'portfolio' / entry['_pack']) as pack:
        image = pack.read(entry['file'])
    if hashlib.sha256(image).hexdigest() != entry['sha256']:
        raise ValueError(f"Image integrity check failed: {entry['file']}")
    return image
