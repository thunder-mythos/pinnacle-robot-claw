"""Read-only packet compatibility evidence; writes only into report/."""
from pathlib import Path
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
BASE = ROOT / 'input/base'
PREFIX = 'https://raw.githubusercontent.com/EZ-Robotics/EZ-Template/v3.2.2/'


def fetch(path):
    req = urllib.request.Request(PREFIX + path, headers={'User-Agent': 'FLM-V2-PROS-EZ-002-validation'})
    return urllib.request.urlopen(req, timeout=30).read()


lines = ['Supplementary upstream inspection: exact v3.2.2 tag, not latest.',
         'Local archive contains headers and EZ-Template.a, but no EZ implementation .cpp.']
for relative in ['include/EZ-Template/slew.hpp', 'include/EZ-Template/drive/drive.hpp']:
    actual = (BASE / relative).read_bytes()
    upstream = fetch(relative)
    same = actual == upstream
    lines.append(f'{relative}: exact bytes equal upstream v3.2.2 = {same}')
    assert same, relative

sources = {
    'src/main.cpp': ['opcontrol_drive_activebrake_set(0.0)', 'opcontrol_curve_default_set(0.0, 0.0)'],
    'src/EZ-Template/drive/user_input.cpp': ['l_out *= (opcontrol_speed_max', 'r_out *= (opcontrol_speed_max',
                                          'void Drive::opcontrol_speed_max_set', 'void Drive::opcontrol_arcade_standard',
                                          'fwd_stick = opcontrol_curve_left', 'turn_stick = opcontrol_curve_right',
                                          'opcontrol_joystick_threshold_iterate(fwd_stick'],
    'src/EZ-Template/slew.cpp': ['sign = util::sgn(target - current)', 'x_intercept = current',
                               'y_intercept = max_speed', 'slope = ', 'error = x_intercept',
                               'if (util::sgn(error) != sign)', 'is_enabled = false',
                               'last_output = ((slope', 'last_output = max_speed'],
}
for relative, needles in sources.items():
    source = fetch(relative).decode().splitlines()
    lines += ['', PREFIX + relative]
    lines.extend(f'{i}: {line}' for i, line in enumerate(source, 1) if any(needle in line for needle in needles))
    if 'user_input' in relative:
        hits = [f'{i}: {line}' for i, line in enumerate(source, 1) if 'slew' in line.lower()]
        lines.append('Case-insensitive slew occurrences in entire user_input.cpp: ' + str(len(hits)))
        lines.extend(hits)

lines += ['', 'No EZ source or firmware changed. Upstream evidence supplements staged headers; '
          'it is not a disassembly or runtime verification of the shipped binary.']
text = '\n'.join(lines) + '\n'
(REPORT / 'ez-compatibility.txt').write_text(text, encoding='utf-8')
print(text)
