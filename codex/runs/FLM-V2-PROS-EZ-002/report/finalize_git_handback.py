"""Publish final evidence on top of the implementation; preserve user checkout."""
from pathlib import Path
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
env['GIT_TERMINAL_PROMPT'] = '0'
env['GCM_INTERACTIVE'] = 'Never'


def git(*args, separate=True, data=None):
    result = subprocess.run(['git','-c','core.autocrlf=false','-c','core.safecrlf=false',*args],
                            cwd=REPO,env=env if separate else os.environ.copy(),input=data,
                            capture_output=True,text=True,encoding='utf-8',errors='replace')
    if result.returncode:
        raise RuntimeError('git '+str(args)+'\n'+result.stdout+result.stderr)
    return result.stdout.strip()


before_status = git('status','--porcelain=v1',separate=False)
before_index = git('diff','--cached','--name-status',separate=False)
before_branch = git('symbolic-ref','--short','HEAD',separate=False)
previous = git('rev-parse',BRANCH)

# Compare committed source/vendor bytes directly, not just a summary or hashes.
checked = []
vendor = json.loads((ROOT / 'report/vendor-manifest.json').read_text())
paths = [row['path'] for row in vendor] + ['src/main.cpp','src/driver_features.cpp','src/mechanisms.cpp',
                                        'src/autons.cpp','include/config.hpp','include/robot.hpp','include/main.h']
for relative in paths:
    result = subprocess.run(['git','show',BRANCH+':'+REL+'/output/'+relative],cwd=REPO,capture_output=True)
    assert result.returncode == 0 and result.stdout == (ROOT / 'output'/relative).read_bytes(), relative
    checked.append('PASS committed bytes: '+relative)
(ROOT / 'report/committed-project-check.txt').write_text('\n'.join(checked)+'\n',encoding='utf-8')

# Completion is established by the built/delivered implementation and open PR.
# This final commit transports that completed run record without changing code.
log = ROOT / 'LOG.md'
with log.open(encoding='utf-8') as f:
    assert f.readline().strip() == '---'
    head = []
    for line in f:
        if line.strip() == '---': break
        head.append(line)
    body = f.read()
assert any(line.strip() == 'last_action: 10' for line in head)
head = ['status: done\n' if line.startswith('status:') else line for line in head]
log.write_text('---\n'+''.join(head)+'---\n'+body,encoding='utf-8')

shutil.copytree(ROOT / 'report',DEST / 'report',dirs_exist_ok=True)
shutil.copy2(log,DEST / 'LOG.md')
git('read-tree',previous)
git('add','--',REL+'/report',REL+'/LOG.md')
paths = git('diff','--cached','--name-only',previous).splitlines()
assert paths and all(p.startswith(REL+'/report/') or p == REL+'/LOG.md' for p in paths)
tree = git('write-tree')
commit = git('commit-tree',tree,'-p',previous,data='[FLM-V2-PROS-EZ-002] Complete validation and delivery record\n')
git('update-ref','refs/heads/'+BRANCH,commit,previous)
push = git('push','origin','refs/heads/'+BRANCH+':refs/heads/'+BRANCH)
remote = git('ls-remote','origin','refs/heads/'+BRANCH).split()[0]
assert remote == commit
assert git('diff','--cached','--name-status',separate=False) == before_index
assert git('symbolic-ref','--short','HEAD',separate=False) == before_branch
assert git('status','--porcelain=v1',separate=False) == before_status
state = {'pr':'https://github.com/thunder-mythos/pinnacle-robot-claw/pull/3', 'branch':BRANCH,
         'head':commit,'implementation_head':previous,'remote_head_verified':remote,
         'build':'passed locally against real PROS 4.2.3','hardware':'not tested',
         'ordinary_index_and_branch_and_preexisting_status':'preserved',
         'final_commit_scope':'report and LOG only','merge':'not attempted'}
(ROOT / 'report/final-delivery.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print(json.dumps(state,indent=2))
