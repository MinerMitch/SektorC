import struct, sys
items = [(sys.argv[1], 'cur_ps', 2302480), (sys.argv[1], 'cur_auto', 38733938),
         (sys.argv[2], 'bk_ps', 2300801), (sys.argv[2], 'bk_offroad', 46421066), (sys.argv[2], 'bk_auto', 46421290)]
for path, label, off in items:
    b = open(path,'rb').read()
    loc = struct.unpack_from('<3d', b, off)
    rot = struct.unpack_from('<3d', b, off+73)
    rot2 = struct.unpack_from('<3d', b, off+81)
    print(label, 'loc', [round(v,6) for v in loc], 'rot@+73 (P,Y,R)', [round(v,6) for v in rot], 'rot@+81', [round(v,6) for v in rot2])
    print('   header bytes loc->rot:', b[off+24:off+73].hex())
