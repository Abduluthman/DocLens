"""Copy the approved, small runtime subset; no model or frontend build required."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
source = root / 'design-kit'
target = root / 'src/doclens/web/static/design'
files = ['styles/tokens.css', 'styles/base.css', 'scripts/theme.js',
         'assets/brand/favicon.svg', 'assets/brand/mark-primary.svg',
         'assets/brand/lockup-primary.svg', 'assets/brand/lockup-reversed.svg',
         'assets/fonts/manrope.woff2', 'assets/fonts/newsreader.woff2',
         'assets/fonts/manrope-OFL.txt', 'assets/fonts/newsreader-OFL.txt',
         'assets/fonts/sources.json']
for name in files:
    destination = target / name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source / name, destination)
# Keep adopted layout primitives separate from the application's behaviour/styles.
shutil.copyfile(source / 'styles/prototype.css', target / 'styles/layout.css')
print(f'Synced {len(files) + 1} approved design files. Application overrides are untouched.')
