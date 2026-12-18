import json,sys,collections
def crc(b):
    c=0xffff
    for x in b:
        c^=x<<8
        for _ in range(8): c=((c<<1)^0x1021)&0xffff if c&0x8000 else (c<<1)&0xffff
    return c
for f in sys.argv[1:]:
    st=collections.Counter(); ops=collections.Counter(); bad=0; n=0; wall=0; seqdup=0
    for l in open(f):
        d=json.loads(l); q=bytes.fromhex(d['request']); r=bytes.fromhex(d['response']); n+=1
        ok=len(q)==24 and q[:2]==b'\xa5\x5a' and crc(q[2:22])==q[22]|q[23]<<8 and q[2]==10
        if not ok: bad+=1
        ok_r = len(r)==160 and crc(r[:158])==r[158]|r[159]<<8 and r[4]==q[4] and r[5]==q[3]
        if not ok_r: bad+=1000
        st[r[6]]+=1; ops[q[3]]+=1; wall+=d['wall_seconds']
    print(f.split('/')[-1], n, 'badframes',bad,'status',dict(st),'ops',dict(sorted(ops.items())),'uart_wall_s',round(wall,2))
