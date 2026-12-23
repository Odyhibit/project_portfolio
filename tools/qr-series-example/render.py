import json, zlib, struct, os
E=json.load(open("ex.json")); M=E["M"]; D=E["D"]; K=E["kind"]; OW=E["owner"]; U=E["unmasked"]; ORD=E["order"]; ex=E["out"]
N=21; Q=2  # quiet zone in figures
os.makedirs("fig",exist_ok=True)
def png(mat,path,scale=12,quiet=4):
    W=(N+2*quiet)*scale; rows=[]
    for y in range(W):
        r=y//scale-quiet; line=bytearray([0])
        for x in range(W):
            c=x//scale-quiet; dark=0<=r<N and 0<=c<N and mat[r][c]
            line.append(0 if dark else 255)
        rows.append(bytes(line))
    raw=b"".join(rows)
    def chunk(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    open(path,"wb").write(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,W,8,0,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
png(M,"fig/hello-world.png"); png(D,"fig/hello-world-smudged.png")
S=20  # px per module in svg
COL=dict(finder="#f08c00",separator="#adb5bd",timing="#2f9e44",format="#1c7ed6",dark="#9c36b5",data="#0ca678",ecc="#e64980",remainder="#868e96")
def grid(mat,ox,oy,fill=None,opac=None,stroke=True):
    out=[f'<rect x="{ox}" y="{oy}" width="{(N+2*Q)*S}" height="{(N+2*Q)*S}" fill="#fff"/>']
    for r in range(N):
        for c in range(N):
            x=ox+(c+Q)*S; y=oy+(r+Q)*S
            f=fill(r,c) if fill else None
            if mat is not None and mat[r][c]: out.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="#111"/>')
            if f: out.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" fill="{f}" fill-opacity="{opac(r,c) if opac else 0.55}"/>')
    return out
def svg(w,h,body,path,title):
    open(path,"w",encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="system-ui,-apple-system,Segoe UI,sans-serif"><title>{title}</title><rect width="{w}" height="{h}" fill="#fff"/>'+"".join(body)+'</svg>')
G=(N+2*Q)*S
def text(x,y,t,size=16,anchor="start",fill="#222",weight="normal"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{t}</text>'
# --- anatomy: colors match the decoder's Mark Components tab (decoder-ui.js getModuleColor)
TOOL={"finder":("#006400","#90EE90"),"separator":("#006400","#90EE90"),"timing":("#00008B","#ADD8E6"),
      "format":("#8B0000","#FFB6C1"),"dark":("#FF0000","#FF0000"),
      "data":("#000000","#FFFFFF"),"padding":("#404040","#D3D3D3"),"ecc":("#5C4326","#EFE4D2")}
def akind(r,c):
    k=K[r][c]; o=OW[r][c]
    if o and o[0]!="rem" and 10<=o[0]<=15: return "padding"
    return k
body=[f'<rect x="0" y="0" width="{G}" height="{G}" fill="#fff"/>']
for r in range(N):
    for c in range(N):
        dk,lt=TOOL[akind(r,c)]; col=dk if M[r][c] else lt
        if col!="#FFFFFF": body.append(f'<rect x="{(c+Q)*S}" y="{(r+Q)*S}" width="{S}" height="{S}" fill="{col}"/>')
body.append(f'<rect x="{Q*S}" y="{Q*S}" width="{N*S}" height="{N*S}" fill="none" stroke="#bbb" stroke-width="1"/>')
labels=[("finder","Finder patterns + separators"),("timing","Timing patterns"),("format","Format information"),("dark","Dark module"),
        ("data","Data"),("padding","Padding"),("ecc","Error correction")]
for i,(k,l) in enumerate(labels):
    y=40+i*38; dk,lt=TOOL[k]
    body.append(f'<rect x="{G+30}" y="{y}" width="14" height="24" fill="{dk}"/>')
    body.append(f'<rect x="{G+44}" y="{y}" width="14" height="24" fill="{lt}" stroke="#bbb" stroke-width="1"/>')
    body.append(text(G+70,y+18,l))
svg(G+320,G,body,"fig/anatomy.svg","Anatomy of a version 1 QR code")
# --- format
fpos={}
N_=N
def fb(i,r,c): fpos[(r,c)]=i
for i in range(6): fb(i,i,8)
fb(6,7,8); fb(7,8,8); fb(8,8,7)
for i in range(9,15): fb(i,8,14-i)
for i in range(8): fb(i,8,N-1-i)
for i in range(8,15): fb(i,N-15+i,8)
fmt=ex["fmt"]
FC={"ecl":"#e8590c","mask":"#9c36b5","bch":"#1c7ed6"}
def field(i):  # i = bit weight, 14 = first bit read
    return "ecl" if i>=13 else ("mask" if i>=10 else "bch")
body=grid(M,0,0,lambda r,c:FC[field(fpos[(r,c)])] if (r,c) in fpos else ("#9c36b5" if K[r][c]=="dark" else "#fff"),lambda r,c:0.45 if (r,c) in fpos else (0.35 if K[r][c]=="dark" else 0.8))
for (r,c),i in fpos.items():
    x=(c+Q)*S+S/2; y=(r+Q)*S+S/2+5
    body.append(text(x,y,str(15-i),12,"middle","#fff" if M[r][c] else "#222","bold"))
body.append(text(G+20,40,"Format bits, numbered 1–15 in reading order",16,weight="bold"))
for j,(k,l) in enumerate([("ecl","1–2: error-correction level"),("mask","3–5: mask pattern"),("bch","6–15: BCH check bits")]):
    y=60+j*32; body.append(f'<rect x="{G+20}" y="{y}" width="22" height="22" fill="{FC[k]}" fill-opacity="0.6"/>'); body.append(text(G+52,y+17,l,15))
body.append(text(G+20,180,f"Stored: {fmt[:2]} {fmt[2:5]} {fmt[5:]}",15))
body.append(text(G+20,215,"Copy 1 starts at the left edge,",14))
body.append(text(G+20,235,"runs right along row 8, then up",14))
body.append(text(G+20,255,"column 8 to the top.",14))
body.append(text(G+20,285,"Copy 2 starts at the bottom of",14))
body.append(text(G+20,305,"column 8 and runs up (1–7), then",14))
body.append(text(G+20,325,"continues along row 8 at the",14))
body.append(text(G+20,345,"top right (8–15).",14))
svg(G+330,G,body,"fig/format.svg","Where the format information is stored")
# --- masking: three panels
fn=lambda r,c:"#dee2e6" if K[r][c] not in("data","ecc","remainder") else None
maskm=[[(K[r][c] in("data","ecc","remainder")) and c%3==0 for c in range(N)] for r in range(N)]
unm=[[U[r][c] if U[r][c] is not None else M[r][c] for c in range(N)] for r in range(N)]
gap=40; body=[]
for i,(mat,lab) in enumerate([(unm,"Data before masking"),(maskm,"Mask 2: column ÷ 3"),(M,"After XOR (the real code)")]):
    ox=i*(G+gap); body+=grid(mat,ox,40,fn,lambda r,c:0.85); body.append(text(ox+G/2,26,lab,18,"middle",weight="bold"))
body.append(text(G+gap/2,40+G/2+8,"⊕",34,"middle")); body.append(text(2*G+1.5*gap,40+G/2+8,"=",34,"middle"))
svg(3*G+2*gap,G+40,body,"fig/masking.svg","Applying mask 2 to the HELLO WORLD data")
# --- zigzag
pal=["#63e6be","#20c997","#96f2d7"]; epal=["#faa2c1","#f06595","#fcc2d7"]
def zf(r,c):
    o=OW[r][c]
    if o is None: return "#dee2e6"
    k=o[0]; return (pal if k<16 else epal)[k%3]
body=grid(unm,0,0,zf,lambda r,c:0.85 if OW[r][c] is None else 0.6)
pts=" ".join(f"{(c+Q)*S+S/2},{(r+Q)*S+S/2}" for r,c in ORD)
body.append(f'<polyline points="{pts}" fill="none" stroke="#1864ab" stroke-width="2" stroke-opacity="0.55"/>')
cent={}
for r in range(N):
    for c in range(N):
        o=OW[r][c]
        if o: cent.setdefault(o[0],[]).append((r,c))
for k,cells in cent.items():
    r=sum(a for a,b in cells)/len(cells); c=sum(b for a,b in cells)/len(cells)
    x=(c+Q)*S+S/2; y=(r+Q)*S+S/2+6
    body.append(f'<circle cx="{x}" cy="{y-6}" r="11" fill="#fff" stroke="#333"/>'); body.append(text(x,y-1,str(k),13,"middle","#111","bold"))
body.append(text(G+20,40,"Codeword placement",16,weight="bold"))
body.append(f'<rect x="{G+20}" y="62" width="22" height="22" fill="#20c997" fill-opacity="0.7"/>'); body.append(text(G+52,79,"Data codewords 0–15"))
body.append(f'<rect x="{G+20}" y="98" width="22" height="22" fill="#f06595" fill-opacity="0.7"/>'); body.append(text(G+52,115,"ECC codewords 16–25"))
body.append(f'<line x1="{G+20}" y1="146" x2="{G+42}" y2="146" stroke="#1864ab" stroke-width="3"/>'); body.append(text(G+52,151,"Reading order (bit by bit)"))
body.append(text(G+20,190,"Shown unmasked. Numbers are",14)); body.append(text(G+20,210,"codeword indices; 0 starts",14)); body.append(text(G+20,230,"in the bottom-right corner.",14))
svg(G+290,G,body,"fig/zigzag.svg","Zigzag placement of codewords in a version 1 QR code")
# --- damage
bad=set(ex["bad"]); sm=ex["smudge"]
body=grid(D,0,0)
for k in bad:
    for (r,c) in cent[k]:
        x=(c+Q)*S; y=(r+Q)*S
        body.append(f'<rect x="{x+1.5}" y="{y+1.5}" width="{S-3}" height="{S-3}" fill="#ffd43b" fill-opacity="0.45" stroke="#f59f00" stroke-width="3"/>')
    rr=sum(a for a,b in cent[k])/len(cent[k]); cc=sum(b for a,b in cent[k])/len(cent[k])
x0=(sm[1]+Q)*S; y0=(sm[0]+Q)*S; w=(sm[3]-sm[1]+1)*S; h=(sm[2]-sm[0]+1)*S
body.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#e03131" stroke-width="2.5" stroke-dasharray="6 4"/>')
body.append(text(G+20,40,"The smudge and what it hit",16,weight="bold"))
body.append(f'<rect x="{G+20}" y="62" width="22" height="22" fill="none" stroke="#e03131" stroke-width="2.5" stroke-dasharray="6 4"/>'); body.append(text(G+52,79,"Smudged area (turned white)"))
body.append(f'<rect x="{G+20}" y="98" width="22" height="22" fill="#ffd43b" fill-opacity="0.45" stroke="#f59f00" stroke-width="3"/>'); body.append(text(G+52,115,"Codewords 1, 3 and 4"))
body.append(text(G+20,150,"Modules that were already white",14)); body.append(text(G+20,170,"are unharmed, so some codewords",14)); body.append(text(G+20,190,"under the smudge still read fine.",14))
svg(G+300,G,body,"fig/damage.svg","The smudge and the three codewords it damaged")
# which codewords lie (partly) under smudge
under=set()
for r in range(sm[0],sm[2]+1):
    for c in range(sm[1],sm[3]+1):
        if OW[r][c]: under.add(OW[r][c][0])
print("under smudge:",sorted(under),"bad:",sorted(bad))
print({k:sorted(v) for k,v in cent.items() if k in (0,1,2,3,4)})
