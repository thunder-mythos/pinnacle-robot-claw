"""Standard official Windows ZIP installation, scoped to tools/."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
TOOLS.mkdir(exist_ok=True)
releases = json.loads((ROOT / 'report/release-assets.json').read_text())
chosen = [
    ('cli', next(a for a in releases['purduesigbots/pros-cli']['assets'] if a['name'].endswith('win-64bit.zip'))),
    ('toolchain', releases['purduesigbots/toolchain']['assets'][0]),
]

def install(item):
    folder, asset = item
    archive = TOOLS / asset['name']
    print('Downloading '+asset['browser_download_url'], flush=True)
    urllib.request.urlretrieve(asset['browser_download_url'], archive)
    assert archive.stat().st_size == asset['size']
    destination = TOOLS / folder
    destination.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            assert (destination / info.filename).resolve().is_relative_to(destination.resolve())
        z.extractall(destination)
    print('Installed '+folder+' in '+str(destination), flush=True)
    return {'directory': str(destination), 'source': asset['browser_download_url']}

with ThreadPoolExecutor(max_workers=2) as pool:
    installed = list(pool.map(install, chosen))
executables = {name: [str(p) for p in TOOLS.rglob(name)] for name in ['pros.exe', 'make.exe', 'arm-none-eabi-g++.exe']}
assert all(executables.values()), executables
state = {'installed': installed, 'executables': executables}
tmp = TOOLS / 'toolchain/tmp'
tmp.mkdir(exist_ok=True)
(ROOT / 'report/toolchain-install.json').write_text(json.dumps(state, indent=2))
print(json.dumps(state, indent=2), flush=True)
