#!/usr/bin/env python3
"""Patch only slot-B entries (RESCUE_DT 0x1A0, RESCUE_KERNEL 0x260) of a WD MCH fw_table.
Usage: patch_fwtable.py STOCK_FW IMAGE DTB OUT_FW"""
import struct, sys
stock, img, dtb, out = sys.argv[1:]
fw = bytearray(open(stock,'rb').read()); k = open(img,'rb').read(); d = open(dtb,'rb').read()
assert len(fw) == 8192 and fw[:8] == b'VERONA__', 'bad fw_table'
assert struct.unpack_from('<H', fw, 8)[0] == sum(fw[0x0A:]) & 0xFFFF, 'stock header checksum invalid'
assert struct.unpack_from('<I', k, 56)[0] == 0x644D5241 and struct.unpack_from('<Q', k, 8)[0] == 0x200000, 'Image not patched arm64'
assert len(k) % 0x1000 == 0 and len(d) == 0x7000 and struct.unpack_from('>I', d, 4)[0] == 0x7000, 'not padded r7 artifacts'
def ent(off, typ, target, sector):
    assert fw[off] == typ, f'entry {off:#x} type {fw[off]:#x} != {typ:#x}'
    t = struct.unpack_from('<I', fw, off+6)[0]; o = struct.unpack_from('<I', fw, off+10)[0]
    assert t == target and o == sector*512, f'entry {off:#x} target {t:#x} offset {o:#x}'
ent(0x1A0, 0x03, 0x01F00000, 0x31000)
ent(0x260, 0x2B, 0x03000000, 0x33800)
orig = bytes(fw)
struct.pack_into('<III', fw, 0x1A0+14, len(d), len(d), sum(d) & 0xFFFFFFFF)
struct.pack_into('<III', fw, 0x260+14, len(k), len(k), sum(k) & 0xFFFFFFFF)
struct.pack_into('<H', fw, 8, sum(fw[0x0A:]) & 0xFFFF)
diff = [i for i in range(8192) if fw[i] != orig[i]]
allowed = set(range(8,10)) | set(range(0x1A0+14,0x1A0+26)) | set(range(0x260+14,0x260+26))
assert set(diff) <= allowed, f'unexpected diff {diff}'
open(out,'wb').write(fw)
print('OK changed bytes:', [hex(i) for i in diff])
print('dtb len', len(d), 'sum', hex(sum(d)&0xFFFFFFFF), 'img len', len(k), 'sum', hex(sum(k)&0xFFFFFFFF))
