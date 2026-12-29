import struct, sys, re
path = sys.argv[1]
b = open(path,'rb').read()
for arg in sys.argv[2:]:
    label, off = arg.split('=')
    off = int(off)
    print('=====', label, off)
    seg = b[off-16:off+260]
    for k in range(0, len(seg)-8, 4):
        d = struct.unpack_from('<d', seg, k)[0]
        f = struct.unpack_from('<f', seg, k)[0]
        print('  %+5d  d=%-22.6f f=%.4f' % (k-16, d if abs(d)<1e12 else float('nan'), f if abs(f)<1e12 else float('nan')))
