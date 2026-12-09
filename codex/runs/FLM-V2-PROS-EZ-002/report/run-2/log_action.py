"""Append an action and update only log metadata; never print old body."""
from pathlib import Path
from datetime import datetime
import sys
root = Path(__file__).resolve().parents[1]
phase, title, tool, objective, outcome = sys.argv[1:6]
p = root / 'LOG.md'
with p.open(encoding='utf-8') as f:
    assert f.readline().strip() == '---'
    head = []
    for line in f:
        if line.strip() == '---':
            break
        head.append(line)
    body = f.read()
n = int(next(line.split(':', 1)[1] for line in head if line.startswith('last_action:'))) + 1
heading = f'### Action {n} - {title}'
head = [('last_action: '+str(n)+'\n') if line.startswith('last_action:') else
        ('last_heading: "'+heading+'"\n') if line.startswith('last_heading:') else line for line in head]
existing = body.rsplit('\n## ', 1)[-1].split('\n', 1)[0]
if existing != phase:
    body += '\n## '+phase+'\n'
body += f'\n{heading}\n- timestamp: {datetime.now().astimezone().isoformat(timespec="seconds")}\n'
body += f'- tools: {tool}\n- objective: {objective}\n- outcome: {outcome}\n'
p.write_text('---\n'+''.join(head)+'---\n'+body, encoding='utf-8')
print(heading)
