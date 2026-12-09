"""Validate the stopped-run handback, without modifying robot code."""
from pathlib import Path
import difflib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
base = ROOT / 'input/base'
with zipfile.ZipFile(ROOT / 'FLM-V2-PROS-EZ-001-full-project.zip') as archive:
    entries = {i.filename.removeprefix('ez-template/'): archive.read(i) for i in archive.infolist()
               if i.filename.startswith('ez-template/') and not i.is_dir()}
    expected = dict(entries)
    config = entries['include/config.hpp'].decode()
    config, substitutions = re.subn(r'(DEFENSE_RETURN_VEL_PCT\s*=\s*)60\.0',
                                   lambda m: m[1] + '40.0', config)
    assert substitutions == 1
    expected['include/config.hpp'] = config.encode()
    diff = ''.join(difflib.unified_diff(entries['include/config.hpp'].decode().splitlines(True),
                                      config.splitlines(True), fromfile='archive/include/config.hpp',
                                      tofile='input/base/include/config.hpp'))
    (REPORT / 'archive-to-base.diff').write_text(diff)
    proof = []
    for folder in ['input/base', 'work', 'output']:
        actual = {str(p.relative_to(ROOT / folder)).replace('\\', '/'): p.read_bytes()
                  for p in (ROOT / folder).rglob('*') if p.is_file()}
        assert actual.keys() == expected.keys(), folder
        assert all(actual[k] == expected[k] for k in expected), folder
        proof.append(f'PASS: {folder}: all {len(actual)} files equal original archive project, '
                     'except only DEFENSE_RETURN_VEL_PCT 60.0 -> 40.0.')
    proof += ['PASS: no EZ header/library differences; no rework changes; base-to-work diff is empty.',
              'BLOCKED: output is the verified, unbuilt BASE, not a completed EZ-002 implementation.']
    (REPORT / 'handback-check.txt').write_text('\n'.join(proof) + '\n')
    print('\n'.join(proof))

ports = [
    ('Drive L1', 'DRIVE_L1_PORT', 10, False, 'blue 6:1'),
    ('Drive L2', 'DRIVE_L2_PORT', 9, False, 'blue 6:1'),
    ('Drive R1', 'DRIVE_R1_PORT', 1, True, 'blue 6:1'),
    ('Drive R2', 'DRIVE_R2_PORT', 2, True, 'blue 6:1'),
    ('Lift L1', 'LIFT_L1_PORT', 7, False, 'green 18:1'),
    ('Lift L2', 'LIFT_L2_PORT', 6, False, 'green 18:1'),
    ('Lift R1', 'LIFT_R1_PORT', 4, True, 'green 18:1'),
    ('Lift R2', 'LIFT_R2_PORT', 5, True, 'green 18:1'),
    ('RearSpinner', 'SPINNER_PORT', 21, False, 'green 18:1'),
    ('IMU', 'IMU_PORT', 15, None, 'sensor'),
    ('Claw', 'CLAW_ADI_PORT', 'A', None, 'pneumatic'),
]
config = (base / 'include/config.hpp').read_text()
main = (base / 'src/main.cpp').read_text()
rows = ['Reference: input/harness/CONTEXT.md v17 device map; Python v17 source is not staged.',
        'All 11 configured devices checked. Reversals checked in src/main.cpp construction.',
        '| Device | v17 reference port | Base/work/output port | Reversed | Type | Result |',
        '|---|---:|---:|---|---|---|']
for device, name, port, reversed_, kind in ports:
    match = re.search(r'constexpr\s+(?:int|char)\s+' + name + r'\s*=\s*([^;]+);', config)
    assert match
    value = match[1].strip().strip("'")
    assert value == str(port), name
    if reversed_ is not None:
        assert ('-cfg::' + name) in main if reversed_ else ('-cfg::' + name) not in main
        assert ('cfg::' + name) in main
    rows.append(f'| {device} | {port} | {value} | {reversed_ if reversed_ is not None else "n/a"} | {kind} | PASS |')
(REPORT / 'device-map.md').write_text('\n'.join(rows) + '\n')
print('PASS: all 11 devices match the staged harness v17 map, including motor reversals.')
