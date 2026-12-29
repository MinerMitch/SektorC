import struct, sys
path = sys.argv[1]
b = open(path,'rb').read()
def find_d(v, tol=0.06):
    hits=[]
    # doubles are 8-aligned? scan all
    for off in range(0, len(b)-8):
        d = struct.unpack_from('<d', b, off)[0]
        if abs(d - v) < tol:
            hits.append(off)
    return hits
for v in [float(x) for x in sys.argv[2:]]:
    h = find_d(v)
    print(v, 'hits', len(h), h[:20])
