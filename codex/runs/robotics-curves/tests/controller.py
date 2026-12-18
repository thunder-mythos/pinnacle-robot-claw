"""Run the linked team loop in Unicorn. No RTOS, devices, EZ or mechanism simulation."""
import sys
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import (UC_ARM_REG_C1_C0_2, UC_ARM_REG_FPEXC, UC_ARM_REG_D0,
                               UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC,
                               UC_ARM_REG_R0, UC_ARM_REG_R1)

Y, ERR = 16, 0x7fffffff  # pros/misc.h and pros/error.h
with open(sys.argv[1], 'rb') as f:
    elf = ELFFile(f)
    entries = [(s.name, s['st_value']) for s in elf.get_section_by_name('.symtab').iter_symbols()]
    symbols = dict(entries)
    data = [(s['sh_addr'], s.data()) for s in elf.iter_sections()
            if s['sh_flags'] & 2 and s['sh_type'] == 'SHT_PROGBITS']
# ARM and Thumb can have separate veneers with the same name.
stubs = {addr & ~1: name for name, addr in entries
         if name.endswith('_veneer') or name in ('_Z12lift_set_pctd', '_Z15spinner_set_pctd', '_Z11claw_togglev')}


def machine():
    cpu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    cpu.mem_map(0x07800000, 0x100000)
    for addr, raw in data:
        cpu.mem_write(addr, raw)
    cpu.reg_write(UC_ARM_REG_SP, 0x078ff000)
    cpu.reg_write(UC_ARM_REG_C1_C0_2, 0xf << 20)
    cpu.reg_write(UC_ARM_REG_FPEXC, 1 << 30)
    return cpu


def run(y):
    cpu = machine()
    frames = []
    arcade = 0

    def hook(cpu, pc, size, user):
        nonlocal arcade
        name = stubs.get(pc)
        if not name:
            return
        result = 0
        if 'get_digital' in name:
            if cpu.reg_read(UC_ARM_REG_R1) == Y and not frames:
                result = y
        elif 'opcontrol_arcade_standard' in name:
            arcade += 1
        elif 'lround' in name:
            result = 127  # unchanged 100% master
        elif 'drive_imu_get' in name:
            cpu.reg_write(UC_ARM_REG_D0, 0)
        elif name == '__delay_veneer':
            assert cpu.reg_read(UC_ARM_REG_R0) == 10
            defense = cpu.mem_read(symbols['_ZL10defense_on'], 1)[0]
            frames.append((arcade, defense))
            arcade = 0
            if len(frames) == 3:
                cpu.emu_stop()
                return
        cpu.reg_write(UC_ARM_REG_R0, result)
        cpu.reg_write(UC_ARM_REG_PC, cpu.reg_read(UC_ARM_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(symbols['opcontrol'], 0, count=20000)
    print(f'Y first read {y}, then 0, 0 -> (EZ arcade calls, defense flag) {frames}')
    return frames


normal, defense = [(1, 0)] * 3, [(0, 1)] * 3
assert run(0) == normal
assert run(1) == defense
assert run(ERR) == (defense if '--baseline' in sys.argv else normal)
print('PASS (team ARM code, external calls stubbed, empty motor vectors)')
