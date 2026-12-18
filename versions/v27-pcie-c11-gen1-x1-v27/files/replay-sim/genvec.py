# campaign jsonl -> vectors for tb_mailbox_replay: one record per engine command,
# bytes [0]=op [1]=seq [2]=flags [3..18]=args [19..176]=expected UART reply bytes 0..157
import json,sys
exec(open(sys.argv[0].replace('mbsim/genvec.py','campscan.py')).read().split('for f in')[0])
src,dst=sys.argv[1],sys.argv[2]; out=[]; skip=0
for l in open(src):
    d=json.loads(l); q=bytes.fromhex(d['request']); r=bytes.fromhex(d['response'])
    if crc(q[2:22])!=q[22]|q[23]<<8 or q[2]!=10: skip+=1; continue
    rec=bytes([q[3],q[4],q[5]])+q[6:22]+r[:158]; assert len(rec)==177
    out.append(rec[::-1].hex())          # $readmemh: MSB first, so byte 0 ends at bits [7:0]
open(dst,'w').write('\n'.join(out)+'\n'); print(dst,len(out),'commands, skipped framing tests',skip)
