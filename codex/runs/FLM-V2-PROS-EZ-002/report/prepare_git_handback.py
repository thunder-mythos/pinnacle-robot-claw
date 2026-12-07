"""Create a packet-only commit without switching/staging the user's dirty checkout."""
from pathlib import Path
from datetime import datetime
import json
import os
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPO = Path('C:/Users/viraa/Viraaj/Corvin/pinnacle-robot-claw')
REL = 'codex/runs/FLM-V2-PROS-EZ-002'
DEST = REPO / REL
BRANCH = 'codex/flm-v2-pros-ez-002-use-ez-as-is'
env = os.environ.copy()
env['GIT_INDEX_FILE'] = str(ROOT / 'tools/packet.index')


def git(*args, separate=True, data=None):
    result = subprocess.run(['git', '-c', 'core.autocrlf=false', '-c', 'core.safecrlf=false', *args],
                            cwd=REPO, env=env if separate else os.environ.copy(), input=data,
                            capture_output=True, text=True, encoding='utf-8', errors='replace')
    if result.returncode:
        raise RuntimeError('git '+str(args)+'\n'+result.stdout+result.stderr)
    return result.stdout.strip()


assert not DEST.exists(), 'Handback destination already exists; refusing to overwrite.'
present = subprocess.run(['git', 'show-ref', '--verify', '--quiet', 'refs/heads/'+BRANCH], cwd=REPO)
assert present.returncode == 1, 'Packet branch already exists; refusing to replace it.'
before = git('status', '--porcelain=v1', separate=False)
staged_before = git('diff', '--cached', '--name-status', separate=False)
active_before = git('symbolic-ref', '--short', 'HEAD', separate=False)
base = git('rev-parse', 'origin/main')
DEST.mkdir(parents=True)
shutil.copytree(ROOT / 'output', DEST / 'output')
shutil.copytree(ROOT / 'report', DEST / 'report')
shutil.copy2(ROOT / 'LOG.md', DEST / 'LOG.md')
shutil.copy2(ROOT / 'FLM-V2-PROS-EZ-002.md', DEST / 'FLM-V2-PROS-EZ-002.md')

git('read-tree', base)
git('add', '--', REL)
paths = git('diff', '--cached', '--name-only', base).splitlines()
assert paths and all(p.startswith(REL+'/') for p in paths)
assert not any('/output/bin/' in p or '/output/.d/' in p for p in paths)
assert not any(p.startswith(('claw/', 'codex/claw/', 'docs/')) for p in paths)
check = subprocess.run(['git','-c','core.autocrlf=false','diff','--cached','--check',base],cwd=REPO,
                       env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
(ROOT / 'report/staged-whitespace.txt').write_text(check.stdout+check.stderr)
assert check.returncode == 0, 'Staged whitespace check failed; see report/staged-whitespace.txt'
tree = git('write-tree')
commit = git('commit-tree', tree, '-p', base, data='[FLM-V2-PROS-EZ-002] Use EZ as-is, drop the team driver loop\n')
git('update-ref', 'refs/heads/'+BRANCH, commit, '0'*40)

after = git('status', '--porcelain=v1', separate=False)
unrelated_after = '\n'.join(line for line in after.splitlines() if line != '?? codex/runs/')
assert unrelated_after == before, (before, after)
assert git('symbolic-ref', '--short', 'HEAD', separate=False) == active_before
assert git('diff', '--cached', '--name-status', separate=False) == staged_before
state = {'branch': BRANCH, 'head': commit, 'base': base, 'destination': str(DEST),
         'active_branch_preserved': active_before, 'staged_paths': len(paths),
         'preexisting_status_unchanged': True, 'user_index_unchanged': True}
(ROOT / 'report/git-handback.json').write_text(json.dumps(state, indent=2))
(ROOT / 'report/staged-paths.txt').write_text('\n'.join(paths)+'\n')
print(json.dumps(state, indent=2))
