from pathlib import Path
from datetime import datetime
import json
import shutil
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
prior = REPORT / 'run-2'
prior.mkdir(exist_ok=True)
shutil.copy2(ROOT / 'LOG.md', prior / 'LOG.md')
shutil.copy2(ROOT / 'FLM-V2-PROS-EZ-002.md', REPORT / 'packet-run-3.md')
for p in list(REPORT.iterdir()):
    if p.is_file() and p.name not in {'resume_setup.py', 'packet-run-3.md'}:
        shutil.move(str(p), str(prior / p.name))

stamp = datetime.now().astimezone().isoformat(timespec='seconds')
log = f'''---
packet: FLM-V2-PROS-EZ-002
run: 3
model: gpt-6.1-sol
effort: high
status: running
last_heading: "### Action 2 - Read the updated packet and preserve run 2"
last_action: 2
---

# Run log - FLM-V2-PROS-EZ-002

## Dispatch

### Action 1 - Resume the authorized packet
- timestamp: {stamp}
- tools: T3 dispatch; functions.exec
- objective: Resume run 2 in the same session using GPT-6.1 Sol High.
- outcome: Received explicit authorization to install PROS first, migrate to EZ 4.0.0-beta.6, and complete the rework and PR. No model switch or delegation. Usage percentage is not exposed by the runtime.

## Startup

### Action 2 - Read the updated packet and preserve run 2
- timestamp: {stamp}
- tools: Get-Content; Get-Command; file inventory; official documentation lookup; Python
- objective: Read updated packet in full and resume the verified base without discarding prior proof.
- outcome: Updated packet read in full; same-session startup harness already read in run 2. Preserved root LOG and all prior report files under report/run-2; run-1 remains intact. Snapshot of revised packet is report/packet-run-3.md. Tool discovery confirms Python/Git available, no PROS/make/ARM compiler. Read official Windows install and EZ migration documentation. Plan recorded.
- notes: New packet resolves all four previous questions. Driver slew dropped; curve 2.1, brake 2.0, threshold 5, lift minimum 25, acceleration-only slew accepted. Installation outside the code envelope is expressly authorized; portable tools will be installed inside this run directory. No hardware claims.
'''
(ROOT / 'LOG.md').write_text(log, encoding='utf-8')

releases = {}
for repo in ['purduesigbots/pros-cli', 'purduesigbots/toolchain', 'EZ-Robotics/EZ-Template']:
    suffix = '/releases/tags/v4.0.0-beta.6' if repo.startswith('EZ-') else '/releases/latest'
    url = 'https://api.github.com/repos/' + repo + suffix
    req = urllib.request.Request(url, headers={'User-Agent': 'FLM-V2-PROS-EZ-002'})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    releases[repo] = {'tag': data['tag_name'], 'url': data['html_url'],
                      'assets': [{k: a[k] for k in ['name', 'size', 'browser_download_url']} for a in data['assets']]}
(REPORT / 'release-assets.json').write_text(json.dumps(releases, indent=2), encoding='utf-8')
print(json.dumps(releases, indent=2))
