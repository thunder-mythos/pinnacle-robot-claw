"""Run with hot.package.elf and the packet's caden-curves.py. Imports the A regression too."""
import ast
import hashlib
import math
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_D0, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0,
                               UC_ARM_REG_R1, UC_ARM_REG_R3)
from controller import ERR, machine, stubs, symbols

source = Path(sys.argv[2]).read_bytes()
digest = hashlib.sha256(source).hexdigest()
print('Python reference SHA-256', digest)
assert digest == 'cc40133874e7ffc5293059f1b33002c67f2e2a44f4793a7621f12344a9773338'
# Use the original math and drive_motors without importing VEXcode or executing its device loop.
tree = ast.parse(source)
reference = {'FORWARD': 1, 'VOLT': 1}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
        reference[node.targets[0].id] = node.value.value
    if isinstance(node, ast.FunctionDef) and node.name in ('move_toward', 'clamp', 'update_speed', 'drive_motors'):
        exec(compile(ast.Module([node], []), sys.argv[2], 'exec'), reference)


def nearest(x):
    return int(math.copysign(math.floor(abs(x) + 0.5), x))


class Motor:
    def spin(self, direction, volts, units):
        self.mv = nearest(max(-12, min(12, volts)) * 1000)


motors = ['L1', 'L2', 'R1', 'R2']
reference.update({key: Motor() for key in motors})
rng = random.Random(65714)
samples = ([(6, -6), (7, -7), (64, -32)] + [(127, 0)] * 15 + [(-127, 0)] * 25 +
           [(0, 0)] * 22 + [(127, 127)] * 15 + [(-127, 127)] * 30 +
           [(0, -127)] * 25 + [(rng.randint(-127, 127), rng.randint(-127, 127)) for _ in range(365)])
cpu = machine()
# beta.6 ARM layout from driver_features_poll disassembly. Two 12-byte std::vectors,
# 20-byte Motor objects, virtual move_voltage at slot four. Capture the call arguments.
base, vtable, voltage = 0x07880000, 0x07881000, 0x07882000
for offset, start in [(16, base), (28, base + 40)]:
    cpu.mem_write(symbols['chassis'] + offset, struct.pack('<III', start, start + 40, start + 40))
for i in range(4):
    cpu.mem_write(base + i * 20, struct.pack('<I', vtable))
cpu.mem_write(vtable + 16, struct.pack('<I', voltage | 1))
stubs[voltage] = 'motor_voltage'
R2, UP, DOWN = 9, 10, 11
frames = []
expected = []
# One A iteration, then R2 + Up to select B. Two team polls per Python sample.
frames.append((0, 0, {}, 1))
expected.append(['arcade'])
for i, (move, turn) in enumerate(samples):
    slow = i == 0 or 70 <= i < 87 or i % 9 == 0
    buttons = {R2: int(slow)}
    frames.extend([(move, turn, {**buttons, UP: int(i == 0)}, 1), (move, turn, buttons, 1)])
    reference['SPEED_MULTIPLIER'] = 0.4 if slow else 1.0
    reference['update_speed'](*(x / 127 if abs(x / 127) >= 0.05 else 0 for x in (move, turn)), 0.01)
    expected.extend([[reference[key].mv for key in motors], []])
# A failed axis, a disconnect, and a failed connection read must all release output.
# A fresh ramp and the slider must apply on return. Switch back to A, then restart B.
frames.extend([(ERR, 0, {}, 1), (127, 0, {}, 0), (127, 0, {}, ERR),
               (127, 0, {DOWN: 1}, 1), (0, 0, {R2: 1, UP: 1}, 1), (0, 0, {}, 1),
               (127, 0, {R2: 1, UP: 1}, 1)])
expected.extend([['stop'], ['stop'], ['stop'], [900] * 4, ['arcade'], ['arcade'], [360] * 4])
outputs = []
labels = []
brake_resets = []
index = 0


def hook(cpu, pc, size, user):
    global index
    name = stubs.get(pc)
    if not name:
        return
    move, turn, buttons, connected = frames[index]
    arg = cpu.reg_read(UC_ARM_REG_R1)
    result = 0
    if 'get_digital' in name:
        result = buttons.get(arg, 0)
    elif 'get_analog' in name:
        result = {1: move, 2: turn}[arg]
    elif 'is_connected' in name:
        result = connected
    elif 'millis' in name:
        result = 5000 + index * 10
    elif 'lround' in name:
        result = nearest(struct.unpack('<d', struct.pack('<Q', cpu.reg_read(UC_ARM_REG_D0)))[0])
    elif 'opcontrol_arcade_standard' in name:
        assert arg == 1
        outputs.append('arcade')
    elif 'opcontrol_drive_activebrake_set' in name:
        brake_resets.append(index)
    elif 'set_text' in name:
        labels.append(bytes(cpu.mem_read(cpu.reg_read(UC_ARM_REG_R3), 14)).decode().strip())
    elif '9drive_set' in name:
        assert arg == 0 and cpu.reg_read(UC_ARM_REG_R0 + 2) == 0
        outputs.append('stop')
    elif name == 'motor_voltage':
        assert cpu.reg_read(UC_ARM_REG_R0) == base + 20 * len(outputs)
        outputs.append(struct.unpack('<i', struct.pack('<I', arg))[0])
    elif name == '__delay_veneer':
        assert cpu.reg_read(UC_ARM_REG_R0) == 10
        assert outputs == expected[index], (index, frames[index], outputs, expected[index])
        outputs.clear()
        index += 1
        if index == len(frames):
            cpu.emu_stop()
            return
    cpu.reg_write(UC_ARM_REG_R0, result & 0xffffffff)
    cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))


cpu.hook_add(UC_HOOK_CODE, hook)
cpu.emu_start(symbols['opcontrol'], 0, count=2000000)
assert index == len(frames)
assert labels == ['Drive A: EZ', 'Drive B: Caden', 'Drive A: EZ', 'Drive B: Caden'], labels
assert brake_resets == [len(frames) - 3]
print('PASS mode messages', labels, 'and active brake re-anchored when returning to A')
print('PASS', index, 'team polls including', len(samples), 'Python ramp samples, four exact mV matches each')
print('PASS deadband, reversal, release, saturation, slow, master, invalid input, disconnect and restart')
print('Stubbed controller, time, lround, EZ and motor interfaces. No hardware or real-time timing claim.')
