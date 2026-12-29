import struct, sys
for path in sys.argv[1:]:
    b = open(path,'rb').read()
    print('FILE', path, len(b))
    for n in [b'SC_PlayerStart_Salzstrasse37', b'BP_Auto_Salzstrasse37', b'BP_SektorC_Offroad_Salzstrasse37']:
        i = b.find(n)
        while i >= 0:
            s = max(0, i-64); e = i+len(n)+400
            chunk = b[s:e]
            print('==', n.decode(), 'at', i)
            # scan doubles
            out=[]
            for off in range(s, e-8):
                d = struct.unpack_from('<d', b, off)[0]
                if d == d and 1e-3 < abs(d) < 2e6 and abs(d) > 0.01:
                    out.append((off-i, round(d,4)))
            print('  doubles:', out[:60])
            i = b.find(n, i+1)
