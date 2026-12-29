import struct, sys
path = sys.argv[1]
b = open(path,'rb').read()
def dump(off, label):
    print('==', label, 'x at', off)
    vals = struct.unpack_from('<6d', b, off)
    print('   6 doubles:', [round(v,6) for v in vals])
    pre = b[off-80:off]
    print('   pre hex:', pre.hex())
    # look for property names nearby before
    window = b[off-400:off+120]
    import re
    print('   names:', [m.group().decode() for m in re.finditer(rb'[A-Za-z_][A-Za-z0-9_]{3,}', window)])
for arg in sys.argv[2:]:
    label, v = arg.split('=')
    v = float(v)
    hits=[off for off in range(0, len(b)-8) if abs(struct.unpack_from('<d', b, off)[0]-v) < 0.06]
    print(label, v, 'hits', hits)
    for h in hits[:3]:
        dump(h, label)
