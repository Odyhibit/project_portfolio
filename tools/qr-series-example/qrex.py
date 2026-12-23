import json, zlib, struct, sys
# ---------- GF(256), primitive 0x11D ----------
EXP=[0]*512; LOG=[0]*256; x=1
for i in range(255):
    EXP[i]=x; LOG[x]=i; x<<=1
    if x&0x100: x^=0x11D
for i in range(255,512): EXP[i]=EXP[i-255]
def mul(a,b): return 0 if a==0 or b==0 else EXP[LOG[a]+LOG[b]]
def inv(a): return EXP[255-LOG[a]]
def div(a,b): return 0 if a==0 else EXP[(LOG[a]-LOG[b])%255]
def pmul(p,q):
    r=[0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q): r[i+j]^=mul(a,b)
    return r
def peval(p,x):  # p highest-first
    r=0
    for c in p: r=mul(r,x)^c
    return r
# ---------- encode HELLO WORLD, 1-M ----------
ALNUM="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
msg="HELLO WORLD"
bits="0010"+format(len(msg),"09b")
pairs=[]
for i in range(0,len(msg),2):
    ch=msg[i:i+2]
    if len(ch)==2: v=ALNUM.index(ch[0])*45+ALNUM.index(ch[1]); bits+=format(v,"011b"); pairs.append((ch,v,11))
    else: v=ALNUM.index(ch); bits+=format(v,"06b"); pairs.append((ch,v,6))
ndata=16; necc=10
cap=ndata*8
term=min(4,cap-len(bits)); bits_before_term=len(bits); bits+="0"*term
fill=(-len(bits))%8; bits+="0"*fill
data=[int(bits[i:i+8],2) for i in range(0,len(bits),8)]
npad=ndata-len(data)
for k in range(npad): data.append([0xEC,0x11][k%2])
gen=[1]
for i in range(necc): gen=pmul(gen,[1,EXP[i]])
rem=data+[0]*necc
for i in range(ndata):
    c=rem[i]
    if c:
        for j,g in enumerate(gen): rem[i+j]^=mul(g,c)
ecc=rem[ndata:]
cw=data+ecc
# ---------- matrix ----------
N=21
M=[[None]*N for _ in range(N)]; kind=[[None]*N for _ in range(N)]
def setf(r,c,v,k): M[r][c]=v; kind[r][c]=k
for (r0,c0) in [(0,0),(0,14),(14,0)]:
    for dr in range(-1,8):
        for dc in range(-1,8):
            r,c=r0+dr,c0+dc
            if 0<=r<N and 0<=c<N:
                if 0<=dr<=6 and 0<=dc<=6:
                    v = dr in(0,6) or dc in(0,6) or (2<=dr<=4 and 2<=dc<=4)
                    setf(r,c,v,"finder")
                else: setf(r,c,False,"separator")
for i in range(8,13):
    setf(6,i,i%2==0,"timing"); setf(i,6,i%2==0,"timing")
MASK=int(sys.argv[1]) if len(sys.argv)>1 else 2
fb=(0<<3)|MASK   # M = 00
rr=fb
for _ in range(10): rr=(rr<<1)^((rr>>9)*0x537)
fmt_raw=(fb<<10)|rr; fmt=fmt_raw^0x5412
def fbit(i): return (fmt>>i)&1==1
# copy 1 (Nayuki: set(x=col,y=row))
for i in range(6): setf(i,8,fbit(i),"format")
setf(7,8,fbit(6),"format"); setf(8,8,fbit(7),"format"); setf(8,7,fbit(8),"format")
for i in range(9,15): setf(8,14-i,fbit(i),"format")
# copy 2
for i in range(8): setf(8,N-1-i,fbit(i),"format")
for i in range(8,15): setf(N-15+i,8,fbit(i),"format")
setf(N-8,8,True,"dark")
masks=[lambda r,c:(r+c)%2==0, lambda r,c:r%2==0, lambda r,c:c%3==0, lambda r,c:(r+c)%3==0,
       lambda r,c:(r//2+c//3)%2==0, lambda r,c:(r*c)%2+(r*c)%3==0,
       lambda r,c:((r*c)%2+(r*c)%3)%2==0, lambda r,c:((r+c)%2+(r*c)%3)%2==0]
owner=[[None]*N for _ in range(N)]   # (codeword index, bit index 0=MSB)
order=[]  # list of (r,c)
i=0; right=N-1
unmasked=[[None]*N for _ in range(N)]
while right>=1:
    if right==6: right=5
    for vert in range(N):
        for j in range(2):
            c=right-j; up=((right+1)&2)==0
            r=N-1-vert if up else vert
            if kind[r][c] is None:
                if i<len(cw)*8:
                    b=(cw[i>>3]>>(7-(i&7)))&1==1; owner[r][c]=(i>>3,i&7)
                else: b=False; owner[r][c]=("rem",0)
                unmasked[r][c]=b; order.append((r,c))
                M[r][c]= b ^ masks[MASK](r,c); kind[r][c]="data" if owner[r][c][0]!="rem" else "remainder"
                if owner[r][c][0]!="rem" and owner[r][c][0]>=ndata: kind[r][c]="ecc"
                i+=1
    right-=2
assert all(M[r][c] is not None for r in range(N) for c in range(N))
# ---------- damage: a smudge that paints a rectangle white ----------
SM=json.loads(sys.argv[2]) if len(sys.argv)>2 else [9,12,13,16]  # r0,c0,r1,c1 inclusive
D=[row[:] for row in M]
for r in range(SM[0],SM[2]+1):
    for c in range(SM[1],SM[3]+1): D[r][c]=False
# ---------- read back from damaged matrix ----------
recv=[0]*len(cw)
for (r,c) in order:
    o=owner[r][c]
    if o[0]=="rem": continue
    b=D[r][c]^masks[MASK](r,c)
    if b: recv[o[0]]|=1<<(7-o[1])
bad=[k for k in range(len(cw)) if recv[k]!=cw[k]]
# ---------- RS decode the way the workbench does (ZXing, Euclid) ----------
S=[peval(recv,EXP[i]) for i in range(necc)]
# Euclid on polys highest-first
def deg(p):
    p=strip(p); return len(p)-1
def strip(p):
    k=0
    while k<len(p)-1 and p[k]==0: k+=1
    return p[k:]
def padd(a,b):
    a=strip(a); b=strip(b)
    if len(a)<len(b): a,b=b,a
    r=a[:]; d=len(a)-len(b)
    for i,v in enumerate(b): r[i+d]^=v
    return strip(r)
def iszero(p): return strip(p)==[0]
def mono(d,c): return [c]+[0]*d
synd=strip(list(reversed(S)))     # coefficient of x^i is S_i
a=mono(necc,1); b=synd
rL,r=a,b; tL,t=[0],[1]; steps=[]
while 2*deg(r)>=necc:
    rLL,tLL=rL,tL; rL,tL=r,t
    r=rLL; q=[0]; lt=inv(strip(rL)[0])
    while deg(r)>=deg(rL) and not iszero(r):
        dd=deg(r)-deg(rL); sc=mul(strip(r)[0],lt)
        q=padd(q,mono(dd,sc)); r=padd(r,pmul(rL,mono(dd,sc)))
    t=padd(pmul(q,tL),tLL)
    steps.append({"q":q,"r":r,"t":t})
s0=inv(t[-1]); sigma=[mul(c,s0) for c in strip(t)]; omega=[mul(c,s0) for c in strip(r)]
# Chien: try every nonzero field element
roots=[]; chien_tests=0
for x in range(1,256):
    chien_tests+=1
    if peval(sigma,x)==0: roots.append(x)
locs=[inv(x) for x in roots]
L=len(recv)
pos=[L-1-LOG[X] for X in locs]
# Forney (ZXing form, base 0)
mags=[]
for i_,X in enumerate(locs):
    xi=inv(X); den=1
    for j_,Y in enumerate(locs):
        if j_!=i_: den=mul(den, mul(Y,xi)^1)
    mags.append(mul(peval(omega,xi),inv(den)))
fixed=recv[:]
for p,m in zip(pos,mags): fixed[p]^=m
# Berlekamp-Massey cross-check (locator in ascending powers)
def bm(S):
    C=[1]; B=[1]; Lb=0; m=1; bb=1
    for n in range(len(S)):
        d=S[n]
        for i in range(1,Lb+1):
            if i<len(C): d^=mul(C[i],S[n-i])
        if d==0: m+=1
        elif 2*Lb<=n:
            T=C[:]; coef=div(d,bb)
            C=C+[0]*max(0,len(B)+m-len(C))
            for i,v in enumerate(B): C[i+m]^=mul(coef,v)
            Lb=n+1-Lb; B=T; bb=d; m=1
        else:
            coef=div(d,bb); C=C+[0]*max(0,len(B)+m-len(C))
            for i,v in enumerate(B): C[i+m]^=mul(coef,v)
            m+=1
    return strip(list(reversed(C)))
out=dict(bits=bits,pairs=pairs,bits_before_term=bits_before_term,term=term,fill=fill,npad=npad,data=data,ecc=ecc,gen=gen,
  mask=MASK,fmt_raw=format(fmt_raw,"015b"),fmt=format(fmt,"015b"),smudge=SM,recv=recv,bad=bad,
  bad_detail=[(k,cw[k],recv[k]) for k in bad],S=S,steps=steps,sigma=sigma,omega=omega,roots=roots,locs=locs,
  pos=pos,mags=mags,ok=fixed==cw,chien_tests=chien_tests,bm=bm(S),
  dark=sum(M[r][c] for r in range(N) for c in range(N)))
json.dump(dict(out=out,M=M,D=D,kind=kind,owner=[[o if o is None else list(o) for o in row] for row in owner],unmasked=unmasked,order=order),open("ex.json","w"))
print(json.dumps(out,indent=None))
