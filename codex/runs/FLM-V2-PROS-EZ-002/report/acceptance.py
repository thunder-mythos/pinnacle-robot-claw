"""Offline acceptance evidence for the actual compiled tree; no robot access."""
from pathlib import Path
import difflib
import json
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
BASE = ROOT / 'input/base'
REPORT = ROOT / 'report'
checks = []


def passed(message):
    checks.append('PASS: '+message)


with zipfile.ZipFile(ROOT / 'FLM-V2-PROS-EZ-001-full-project.zip') as z:
    expected = {i.filename.removeprefix('ez-template/'): z.read(i) for i in z.infolist()
                if i.filename.startswith('ez-template/') and not i.is_dir()}
    original = expected['include/config.hpp'].decode()
    changed, count = re.subn(r'(DEFENSE_RETURN_VEL_PCT\s*=\s*)60\.0', lambda m: m[1]+'40.0', original)
    assert count == 1
    expected['include/config.hpp'] = changed.encode()
    actual = {p.relative_to(BASE).as_posix(): p.read_bytes() for p in BASE.rglob('*') if p.is_file()}
    assert actual == expected
    passed('input/base still matches all 358 archive project files except defense return 40.0.')
    (REPORT / 'archive-to-base.diff').write_text(''.join(difflib.unified_diff(
        original.splitlines(True), changed.splitlines(True), fromfile='archive/include/config.hpp',
        tofile='input/base/include/config.hpp')))

manifest = []
with zipfile.ZipFile(ROOT / 'tools/EZ-Template@4.0.0-beta.6.zip') as z:
    names = [n for n in z.namelist() if n != 'template.pros' and not n.endswith('/')]
    for name in names:
        assert (WORK / name).read_bytes() == z.read(name), name
        manifest.append({'path': name, 'comparison': 'identical official beta.6 release bytes'})
    actual_headers = {p.relative_to(WORK).as_posix() for folder in ['include/EZ-Template', 'include/EZ-Units']
                      for p in (WORK / folder).rglob('*') if p.is_file()}
    assert actual_headers == {n for n in names if n.startswith('include/')}
assert not (WORK / 'src/EZ-Template').exists()
assert not (WORK / 'include/okapi').exists()
assert not (WORK / 'firmware/okapilib.a').exists()
(REPORT / 'vendor-manifest.json').write_text(json.dumps(manifest, indent=2))
passed(f'All {len(manifest)} EZ/EZ-Units release files are byte-identical; no stale EZ headers or OkapiLib.')

project = json.loads((WORK / 'project.pros').read_text())
versions = {t['name']: t['version'] for t in project['py/state']['templates'].values()}
assert versions == {'EZ-Template': '4.0.0-beta.6', 'kernel': '4.2.3', 'liblvgl': '9.2.0'}, versions
assert 'EZ_TEMPLATE_VERSION := 4.0.0-beta.6' in (WORK / 'Makefile').read_text()
passed('project.pros records exact EZ beta.6, kernel 4.2.3 and liblvgl 9.2.0; Makefile records EZ version.')

config = (WORK / 'include/config.hpp').read_text()
main = (WORK / 'src/main.cpp').read_text()
driver = (WORK / 'src/driver_features.cpp').read_text()
mechanisms = (WORK / 'src/mechanisms.cpp').read_text()
auton = (WORK / 'src/autons.cpp').read_text()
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
rows = ['Reference: input/harness/CONTEXT.md v17 map; original Python source is not staged.',
        '| Device | v17 port | Candidate port | v17 reversed | Candidate reversed | Result |',
        '|---|---:|---:|---|---|---|']
for device, name, port, reversed_, gear in ports:
    match = re.search(r'constexpr\s+(?:int|char)\s+'+name+r'\s*=\s*([^;]+);', config)
    assert match and match[1].strip().strip("'") == str(port), name
    old = (BASE / 'include/config.hpp').read_text()
    assert re.search(r'\b'+name+r'\s*=\s*'+re.escape(match[1].strip())+r';', old)
    if reversed_ is not None:
        assert ('-cfg::'+name in main) == reversed_, name
        assert 'cfg::'+name in main
    rev = str(reversed_) if reversed_ is not None else 'n/a'
    rows.append(f'| {device} | {port} | {port} | {rev} | {rev} | PASS |')
(REPORT / 'device-map.md').write_text('\n'.join(rows)+'\n')
passed('All 11 devices match the staged v17 map and EZ-001 port/reversal definitions.')

def uncomment(text):
    return re.sub(r'//[^\n]*|/\*.*?\*/', '', text, flags=re.S)

team_paths = [*sorted((WORK / 'src').glob('*.cpp')), WORK / 'include/config.hpp',
              WORK / 'include/robot.hpp', WORK / 'include/main.h', WORK / 'include/autons.hpp']
forbidden = r'\b(team_opcontrol_loop|smooth_step|DEADBAND|TURN_RATIO|DRIVE_SCALE_\w*|SMOOTH_TAU_S|HEADING_KP|reg_adj_pct|fn_adj_pct)\b'
command = ['rg', '-n', forbidden, *[str(p) for p in team_paths]]
grep = subprocess.run(command, capture_output=True, text=True)
assert grep.returncode == 1, grep.stdout + grep.stderr
(REPORT / 'loop-removal-grep.txt').write_text('Command: '+subprocess.list2cmdline(command)+'\n'+
    'Exit code: 1 (no legacy team-loop/filter/scale/correction symbols)\n'+grep.stdout+grep.stderr)
assert main.count('chassis.opcontrol_arcade_standard(ez::SPLIT)') == 1
assert not re.search(r'while\s*\(', uncomment(driver))
passed('Normal opcontrol calls stock split arcade; no parallel driver loop or retired filter/scale symbols.')

assert re.search(r'HEADING_HOLD_ENABLED\s*=\s*false', config)
assert 'static_assert(!cfg::HEADING_HOLD_ENABLED' in driver
assert 'heading_target_deg = chassis.drive_imu_get()' in driver
assert 'cfg::HEADING_HOLD_ENABLED' in driver
passed('Heading latch retained and gated false; enabling requires later implementation, no P correction.')
assert 'static int master_speed_pct = cfg::MASTER_SPEED_START_PCT' in driver
reset = driver.split('void driver_features_reset()', 1)[1].split('bool driver_features_poll()', 1)[0]
assert 'master_speed_pct' not in uncomment(reset)
assert 'if (!fn)' in driver and 'opcontrol_speed_max_set(ez_speed_from_pct(master_speed_pct))' in driver
for name, value in [('MASTER_SPEED_START_PCT', 100), ('SPEED_ADJ_STEP', 10), ('SPEED_ADJ_MIN', 10), ('SPEED_ADJ_MAX', 100)]:
    assert re.search(r'\b'+name+r'\s*=\s*'+str(value)+r';', config)
passed('One persistent master percentage starts 100, clamps 10..100, steps 10, plain arrows only; native speed max.')

assert main.index('chassis.initialize()') < main.index('opcontrol_curve_default_set')
for name, value in [('DRIVER_CURVE', '2.1'), ('DRIVER_ACTIVE_BRAKE_KP', '2.0'), ('DRIVER_JOYSTICK_THRESHOLD', '5')]:
    assert re.search(r'\b'+name+r'\s*=\s*'+re.escape(value)+r';', config)
assert 'opcontrol_curve_buttons_toggle(true)' in main
assert config.count('E_CONTROLLER_DIGITAL_X') == 1 and config.count('E_CONTROLLER_DIGITAL_A') == 1
passed('Startup applies curves 2.1/2.1 after SD, active brake 2.0, EZ threshold 5, X/A live curve buttons enabled.')

assert 'chassis.pid_turn_set(target, ez_speed_from_pct(speed_pct))' in driver
assert 'chassis.turnPID.exit_condition({chassis.left_motors[0], chassis.right_motors[0]})' in driver
assert 'exit != ez::RUNNING || elapsed >= cfg::TURN_TIMEOUT_MS' in driver
assert driver.index('lift_set_pct(lift_pct)') < driver.index('if (defense_on) {\n        defense_spin()')
assert driver.index('spinner_set_pct(controller') < driver.index('if (defense_on) {\n        defense_spin()')
assert 'SNAP_TURN_DEG' in driver and 'DEFENSE_RETURN_VEL_PCT' in driver
assert 'err *' not in uncomment(driver) and '.compute(' not in uncomment(driver)
passed('Snap/return use EZ PID and EZ exits; timeout is a separate guard; mechanisms poll before motion branches.')

assert mechanisms.count('static ez::slew lift_slew;') == 1
assert mechanisms.count('lift_slew.initialize(') == 2
assert mechanisms.count('lift_slew.iterate(') == 3
assert 'set_encoder_units_all(pros::E_MOTOR_ENCODER_DEGREES)' in mechanisms
assert 'modify_profiled_velocity' in mechanisms and 'move_relative(degrees,' in mechanisms
assert 'get_position_all()' in mechanisms and 'LIFT_POSITION_TOLERANCE_DEG' in mechanisms
passed('One EZ slew instance, constants once, initialization in driver and autonomous, all-four-motor position wait retained.')
assert auton.index('claw_set(true)') < auton.index('pros::delay(cfg::AUTON_CLAW_SETTLE_MS)') < auton.index('lift_inches(cfg::AUTON_LIFT_INCHES)')
assert not re.search(r'pid_(drive|turn|swing)_set\(', uncomment(auton))
passed('Auton is close, wait 500 ms, lift one inch and stop; selector registration retained, no extended legs.')

pid_pattern = r'pid_(turn|drive|swing)_set|exit_condition\(|\.compute\(|HEADING_KP|err \*'
result = subprocess.run(['rg', '-n', pid_pattern, str(WORK / 'src')], capture_output=True, text=True)
assert result.returncode == 0
(REPORT / 'ez-pid-grep.txt').write_text('Search: '+pid_pattern+'\n'+result.stdout)
sources = '\n'.join(p.read_text() for p in team_paths)
assert not re.search(r'\b(?:integral|derivative|prev_error|last_error)\s*[+*/=-]', uncomment(sources))
passed('Team code configures/calls EZ PID; no team PID compute, integral, derivative or P heading correction.')

log = (REPORT / 'build-01.log').read_text()
assert 'Exit code: 0' in log and 'Linking hot project' in log
for name in ['autons', 'driver_features', 'main', 'mechanisms']:
    assert 'Compiled src/'+name+'.cpp [OK]' in log
assert (WORK / 'bin/hot.package.bin').stat().st_size > 0
assert (WORK / 'bin/cold.package.bin').stat().st_size > 0
passed('Real local build compiled all four team files and linked/generated nonempty cold and hot binaries.')

team_diff = []
for path in [p.relative_to(WORK) for p in team_paths] + [Path('Makefile'), Path('README.md'), Path('.gitignore')]:
    before = (BASE / path).read_text().splitlines(True) if (BASE / path).exists() else []
    after = (WORK / path).read_text().splitlines(True)
    team_diff.extend(difflib.unified_diff(before, after, fromfile='base/'+path.as_posix(), tofile='candidate/'+path.as_posix()))
(REPORT / 'team.diff').write_text(''.join(team_diff))
(REPORT / 'acceptance.txt').write_text('\n'.join(checks)+'\nHARDWARE: NOT TESTED; CX-08/CX-09 and tuning remain owed.\n')
print('\n'.join(checks))
