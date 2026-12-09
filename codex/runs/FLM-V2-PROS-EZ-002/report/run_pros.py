"""Run installed PROS with the standard Windows toolchain environment and log raw output."""
from pathlib import Path
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = Path(__file__).resolve().parents[1]
cli = ROOT / 'tools/cli/pros.exe'
usr = ROOT / 'tools/toolchain/usr'
env = os.environ.copy()
env['PROS_TOOLCHAIN'] = str(usr)
env['PATH'] = os.pathsep.join([str(cli.parent), str(usr / 'bin'), env['PATH']])
env['PYTHONIOENCODING'] = 'utf-8'
env['PYTHONUTF8'] = '1'
log_name, *args = sys.argv[1:]
target = ROOT / 'report' / log_name
command = [str(cli), *args]
with target.open('w', encoding='utf-8') as log:
    header = 'Command: '+subprocess.list2cmdline(command)+'\nWorking directory: '+str(ROOT / 'work')+'\n'
    log.write(header)
    print(header, flush=True)
    process = subprocess.Popen(command, cwd=ROOT / 'work', env=env, stdin=sys.stdin,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    for raw in iter(process.stdout.readline, b''):
        try:
            line = raw.decode('utf-8')
        except UnicodeDecodeError:
            line = raw.decode('cp1252', errors='replace')
        log.write(line)
        log.flush()
        print(line, end='', flush=True)
    code = process.wait()
    log.write('\nExit code: '+str(code)+'\n')
print('Exit code: '+str(code), flush=True)
sys.exit(code)
