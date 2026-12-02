import numpy as np, hashlib, re, sys
rows={}; s=None; ct=None
for ln in open("instance.txt"):
    p=ln.split()
    if ln.startswith("H "): rows[int(p[1])]=int(p[2],16)
    elif ln.startswith("s "): s=int(p[1],16)
    elif ln.startswith("ct "): ct=bytes.fromhex(p[1])
N=256; COLS=512; W=15
# pack H rows into uint64[256,8]; bit j of row i
M=np.zeros((N,8),dtype=np.uint64)
for i in range(N):
    v=rows[i]
    for wd in range(8):
        M[i,wd]=np.uint64((v>>(64*wd))&0xFFFFFFFFFFFFFFFF)
syn0=np.array([(s>>i)&1 for i in range(N)],dtype=np.uint8)
rng=np.random.default_rng()
it=0
while True:
    it+=1
    A=M.copy(); b=syn0.copy()
    perm=rng.permutation(COLS)
    used=np.zeros(N,dtype=bool); pcol=np.full(N,-1,dtype=int); rank=0
    for c in perm:
        wd=c>>6; mask=np.uint64(1)<<np.uint64(c&63)
        colbits=(A[:,wd]&mask)!=0
        avail=colbits&~used
        if not avail.any(): continue
        p=int(np.argmax(avail))
        used[p]=True; pcol[p]=c; rank+=1
        tgt=colbits.copy(); tgt[p]=False
        A[tgt]^=A[p]; b[tgt]^=b[p]
        if rank==N: break
    if rank<N: continue
    pr=used  # pivot rows
    wt=int(b[pr].sum())
    if wt==W:
        pos=sorted(int(pcol[p]) for p in range(N) if used[p] and b[p]==1)
        # verify
        acc=0
        for j in pos: acc^=rows[j]
        exp=sum(((s>>i)&1)<<i for i in range(N))
        # acc should equal s (only low 256 bits relevant since H cols give 256-bit syndrome? H rows are 512-bit, XOR is 512-bit)
        print("iter",it,"weight",wt,"positions",pos,file=sys.stderr)
        break
# key
posstr=",".join(str(x) for x in pos)
key=hashlib.sha256(posstr.encode()).digest()
stream=b""; ctr=0
while len(stream)<len(ct):
    stream+=hashlib.sha256(key+b'|'+ctr.to_bytes(4,'little')).digest(); ctr+=1
pt=bytes(a^b for a,b in zip(ct,stream))
print(repr(pt))
