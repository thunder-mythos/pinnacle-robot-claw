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


if DEST.exists():
    # Resume only our partially prepared, byte-identical handback after a local
    # verification failure; never accept an unrelated pre-existing directory.
    assert {p.name for p in DEST.iterdir()} == {'output', 'report', 'LOG.md', 'FLM-V2-PROS-EZ-002.md'}
    expected = {p.relative_to(ROOT / 'output'): p.read_bytes() for p in (ROOT / 'output').rglob('*') if p.is_file()}
    actual = {p.relative_to(DEST / 'output'): p.read_bytes() for p in (DEST / 'output').rglob('*') if p.is_file()}
    assert actual == expected, 'Existing handback differs; refusing to overwrite.'
present = subprocess.run(['git', 'show-ref', '--verify', '--quiet', 'refs/heads/'+BRANCH], cwd=REPO)
assert present.returncode == 1, 'Packet branch already exists; refusing to replace it.'
before = '\n'.join(line for line in git('status', '--porcelain=v1', separate=False).splitlines()
                   if line != '?? codex/runs/')
staged_before = git('diff', '--cached', '--name-status', separate=False)
active_before = git('symbolic-ref', '--short', 'HEAD', separate=False)
base = git('rev-parse', 'origin/main')
if not DEST.exists():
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
check = subprocess.run(['git','-c','core.autocrlf=false','-c','core.whitespace=cr-at-eol','diff','--cached','--check',base],cwd=REPO,
                       env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
(ROOT / 'report/staged-whitespace.txt').write_text(check.stdout+check.stderr, encoding='utf-8')
# Official vendor files and raw historical logs retain their exact whitespace.
# Check the authored project surface independently; never fix vendor formatting.
team = [REL+'/output/'+path for path in ['src', 'include/config.hpp', 'include/robot.hpp',
        'include/main.h', 'Makefile', 'README.md', '.gitignore']]
team_check = subprocess.run(['git','-c','core.autocrlf=false','-c','core.whitespace=cr-at-eol,-blank-at-eof',
                            'diff','--cached','--check',base,'--',*team],
                           cwd=REPO,env=env,capture_output=True,text=True,encoding='utf-8',errors='replace')
(ROOT / 'report/team-whitespace.txt').write_text(team_check.stdout+team_check.stderr, encoding='utf-8')
assert team_check.returncode == 0, 'Authored project whitespace check failed'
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
         'preexisting_status_unchanged': True, 'user_index_unchanged': True,
         'authored_whitespace_check': 'passed', 'full_whitespace_check': 'vendor/raw-log findings retained'}
(ROOT / 'report/git-handback.json').write_text(json.dumps(state, indent=2), encoding='utf-8')
(ROOT / 'report/staged-paths.txt').write_text('\n'.join(paths)+'\n', encoding='utf-8')
print(json.dumps(state, indent=2))
