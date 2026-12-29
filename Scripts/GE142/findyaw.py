import struct, sys
for path in sys.argv[1:]:
    b = open(path,'rb').read()
    print('FILE', path)
    for v in (-34.7, -169.0, -30.6):
        hits=[off for off in range(0, len(b)-8) if abs(struct.unpack_from('<d', b, off)[0]-v) < 0.05]
        hitsf=[off for off in range(0, len(b)-4) if abs(struct.unpack_from('<f', b, off)[0]-v) < 0.05]
        print(' ', v, 'double hits', len(hits), hits[:30], ' float hits', len(hitsf), hitsf[:30])
