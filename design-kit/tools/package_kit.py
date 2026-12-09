"""Build and verify the versioned local design-kit handoff. Standard library only."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root / 'tools/check.py')], check=True)
version = json.loads((root / 'tokens/tokens.json').read_text(encoding='utf-8'))['version']
manifest = {'version': version, 'files': {}}
for path in sorted(root.rglob('*')):
    if path.is_file() and path != root / 'manifest.json':
        manifest['files'][path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
(root / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
destination = root.parent / 'dist'
destination.mkdir(exist_ok=True)
archive = destination / f'DocLens-Design-Kit-{version}.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as output:
    for path in sorted(root.rglob('*')):
        if path.is_file():
            output.write(path, 'DocLens-Design-Kit/' + path.relative_to(root).as_posix())
with zipfile.ZipFile(archive) as output:
    assert output.testzip() is None
    for name, expected in manifest['files'].items():
        assert hashlib.sha256(output.read('DocLens-Design-Kit/' + name)).hexdigest() == expected
checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(checksum + '  ' + archive.name + '\n', encoding='utf-8')
print(f'Verified {len(manifest["files"]) + 1} files in {archive.name}; {archive.stat().st_size / 1048576:.2f} MiB')
