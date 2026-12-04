"""Fetch the pinned KaTeX browser assets; run only when updating vendor files."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
from urllib.request import urlopen

VERSION = '0.19.1'
ROOT = Path(__file__).resolve().parents[1]
URL = f'https://registry.npmjs.org/katex/-/katex-{VERSION}.tgz'


def main():
    with urlopen(URL, timeout=60) as response:
        data = response.read()
    destination = ROOT / 'website/static/vendor/katex'
    destination.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        for member in archive.getmembers():
            name = member.name
            if name in ('package/dist/katex.min.js', 'package/dist/katex.min.css'):
                relative = name.removeprefix('package/dist/')
            elif name.startswith('package/dist/fonts/') and name.endswith(('.woff2', '.woff', '.ttf')):
                relative = name.removeprefix('package/dist/')
            elif name == 'package/LICENSE':
                relative = 'LICENSE'
            else:
                continue
            target = (destination / relative).resolve()
            if not target.is_relative_to(destination.resolve()) or not member.isfile():
                raise ValueError(f'Unexpected archive member: {name}')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.extractfile(member).read())
    (destination / 'version.json').write_text(json.dumps({
        'version': VERSION, 'source': URL, 'archive_sha256': hashlib.sha256(data).hexdigest(),
        'license': 'MIT',
    }, indent=2) + '\n', encoding='utf-8')
    print(f'Vendored KaTeX {VERSION} with local fonts: {destination}')


if __name__ == '__main__':
    main()
