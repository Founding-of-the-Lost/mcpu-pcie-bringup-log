import sys, struct
REG = {0:"CRC",1:"FAR",2:"FDRI",3:"FDRO",4:"CMD",5:"CTL0",6:"MASK",7:"STAT",8:"LOUT",9:"COR0",10:"MFWR",11:"CBC",12:"IDCODE",13:"AXSS",14:"COR1",16:"WBSTAR",17:"TIMER",19:"RBCRC_SW",22:"BOOTSTS",24:"CTL1",31:"BSPI"}
def parse(path, limit=60):
    d = open(path,"rb").read()
    i = d.find(b"\xaa\x99\x55\x66")
    print("##", path, "len", len(d), "sync@", i)
    # show bytes before sync (bus width detect)
    print("  pre-sync tail:", d[i-24:i].hex())
    i += 4; n = 0; last = None
    while i + 4 <= len(d) and n < limit:
        w, = struct.unpack(">I", d[i:i+4]); i += 4
        t = w >> 29
        if t == 1:
            op = (w >> 27) & 3; reg = (w >> 13) & 0x1f; cnt = w & 0x7ff; last = reg
        elif t == 2:
            op = (w >> 27) & 3; reg = last; cnt = w & 0x7ffffff
        else:
            print("  ?? %08x" % w); n += 1; continue
        name = REG.get(reg, str(reg))
        if op == 0:
            continue  # NOOP
        if reg in (2, 3) or cnt > 8:
            print("  %s %s count=%d (data skipped)" % ("W" if op==2 else "R", name, cnt)); i += 4*cnt; n += 1; continue
        vals = [struct.unpack(">I", d[i+4*k:i+4*k+4])[0] for k in range(cnt)]; i += 4*cnt
        print("  %s %-7s %s" % ("W" if op==2 else "R", name, " ".join("%08x" % v for v in vals))); n += 1
for p in sys.argv[1:]:
    parse(p)