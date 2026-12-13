import sys, os, struct, collections
sys.path.insert(0,"../decomp/tools")
import dmgfx
from dmgfx import read_dat, expand
from dmgfx_png import st_to_rgb, palettes_from_item562
from PIL import Image, ImageDraw, ImageFont

SRC="DM v1.2 English"
B=os.path.join(SRC,"files")+"/"
items,st,un=read_dat(B+"GRAPHICS.DAT")
NGFX=len(items); COMP=list(st); DECOMP=list(un)
PALS=palettes_from_item562(items,st,un)
PAL=[st_to_rgb(c) for c in PALS[0]]
GFXSIZE=os.path.getsize(B+"GRAPHICS.DAT")
def raw(i): return bytes(dmgfx.lzw_decompress(items[i],un[i])) if COMP[i]!=DECOMP[i] else bytes(items[i])

# ---------------------------------------------------------------- the LZW 0x90 RLE stage
def lzw_stage1(src, out_len):
    """LZW only, WITHOUT the 0x90 run-length stage - so we can measure it"""
    pos=0; remaining=len(src); buf=b''; bit_index=0; bit_count=0
    code_bits=9; max_code=511; flushed=False; next_code=257; ABS=4096
    prefix=[0]*ABS; append=bytearray(ABS)
    for c in range(256): append[c]=c
    def get_code():
        nonlocal pos,remaining,buf,bit_index,bit_count,code_bits,max_code,flushed
        if flushed or bit_index>=bit_count or next_code>max_code:
            if next_code>max_code:
                code_bits_=code_bits+1
                globals()['_']=0
            if next_code>max_code:
                pass
        return None
    return None    # unused; see lzw_codes below

def lzw_codes(src):
    """yield the raw LZW codes and the pre-RLE byte stream, mirroring F495/F497"""
    pos=0; remaining=len(src); buf=b''; bit_index=0; bit_count=0
    code_bits=9; max_code=511; flushed=False; next_code=257; ABS=4096
    prefix=[0]*ABS; append=bytearray(ABS)
    for c in range(256): append[c]=c
    codes=[]
    def get_code():
        nonlocal pos,remaining,buf,bit_index,bit_count,code_bits,max_code,flushed,next_code
        if flushed or bit_index>=bit_count or next_code>max_code:
            if next_code>max_code:
                code_bits+=1
                max_code = ABS if code_bits==12 else (1<<code_bits)-1
            if flushed:
                code_bits=9; max_code=511; flushed=False
            take = code_bits if remaining>code_bits else remaining
            if take<=0: return -1
            buf=src[pos:pos+take]; pos+=take; remaining-=take
            bit_index=0; bit_count=(take<<3)-(code_bits-1)
        i=bit_index; need=code_bits; p=i>>3; i&=7
        val=buf[p]>>i; p+=1; need-=8-i; sh=8-i
        if need>=8: val|=buf[p]<<sh; p+=1; sh+=8; need-=8
        if need>0:  val|=(buf[p]&((1<<need)-1))<<sh
        bit_index+=code_bits
        return val & 0xFFFF
    pre=bytearray()          # the stream BEFORE the 0x90 RLE stage
    old=get_code()
    if old==-1: return codes,pre
    codes.append(old); ch=old; pre.append(old&0xFF)
    while True:
        code=get_code()
        if code==-1: break
        codes.append(code)
        if code==256:
            prefix=[0]*ABS; next_code=256; flushed=True
            code=get_code()
            if code==-1: break
            codes.append(code)
        new=code; stack=[]
        if code>=next_code: stack.append(ch); code=old
        while code>=256:
            stack.append(append[code]); code=prefix[code]
        ch=append[code]; stack.append(ch)
        for c in reversed(stack): pre.append(c)
        if next_code<ABS:
            prefix[next_code]=old; append[next_code]=ch; next_code+=1
        old=new
    return codes,pre

# ---------------------------------------------------------------- the bitmap command stream
CMDNAME=["single pixel","short run","run 8-bit","run 16-bit","literals 8-bit",
         "literals 16-bit","copy above 8-bit","copy above 16-bit"]
CMDCOL =[0,1,2,3,4,5,6,7]
def classify(b, wide):
    if not (b & 0x80): return 0 if (b>>4)==0 else 1
    if not (b & 0x10): return 3 if wide else 2
    if not (b & 0x20): return 5 if wide else 4
    return 7 if wide else 6

UNIT=[[0xFFFF if (c>>pl)&1 else 0 for pl in range(4)] for c in range(16)]

def expand_traced(graphic):
    """F466 reimplemented, recording which command class produced each pixel"""
    if len(graphic)<4: return None
    w,h=struct.unpack_from('>HH',graphic,0)
    if not (0<w<=1024 and 0<h<=1024): return None
    bw=((w+15)>>1)&0xFFF8
    nunits=(bw//8)*h
    planes=[[0]*4 for _ in range(nunits)]
    trace=[[-1]*16 for _ in range(nunits)]
    u=0; d0=15; p=4
    tally=collections.Counter(); pxtally=collections.Counter()
    def mark(n,cls):
        nonlocal u,d0
        for _ in range(n):
            if u>=nunits: return
            trace[u][15-d0]=cls
            d0-=1
            if d0<0: u+=1; d0=15
    def draw_unit(src,count,cls):
        nonlocal u,d0
        start_u,start_d=u,d0
        c=count
        while c>0 and u<nunits:
            n=min(d0+1,c)
            mask=((1<<(d0+1))-1)&~((1<<(d0+1-n))-1)
            cur=planes[u]
            for pl in range(4): cur[pl]|=src[pl]&mask
            c-=n; d0-=n
            if d0<0: u+=1; d0=15
        u,d0=start_u,start_d
        mark(count,cls); pxtally[cls]+=count
    def draw_pixel(color,cls):
        nonlocal u,d0
        if u>=nunits: return
        bit=1<<d0; cur=planes[u]
        for pl in range(4):
            if (color>>pl)&1: cur[pl]|=bit
        trace[u][15-d0]=cls; pxtally[cls]+=1
        d0-=1
        if d0<0: u+=1; d0=15
    def read_above(count,cls):
        nonlocal u,d0
        upu=u-(bw//8)
        for _ in range(count):
            if u>=nunits: return
            src=[0,0,0,0]
            if upu>=0:
                bit=1<<d0
                for pl in range(4):
                    if planes[upu][pl]&bit: src[pl]=1
            cur=planes[u]
            for pl in range(4):
                if src[pl]: cur[pl]|=1<<d0
            trace[u][15-d0]=cls; pxtally[cls]+=1
            d0-=1
            if d0<0: u+=1; upu+=1; d0=15
    while u<nunits and p<len(graphic):
        b=graphic[p]; p+=1
        wide=bool(b&0x40) and bool(b&0x80)
        cls=classify(b,wide); tally[cls]+=1
        if b&0x80:
            param=b&0x0F
            if p>=len(graphic): break
            cnt=graphic[p]; p+=1
            if b&0x40:
                if p>=len(graphic): break
                cnt=(cnt<<8)|graphic[p]; p+=1
            cnt+=1
            if not (b&0x10):
                draw_unit(UNIT[param],cnt,cls)
            elif not (b&0x20):
                if cnt&1: draw_pixel(param,cls); cnt-=1
                for _ in range(cnt//2):
                    if p>=len(graphic): break
                    byte=graphic[p]; p+=1
                    draw_pixel(byte>>4,cls); draw_pixel(byte&0x0F,cls)
            else:
                read_above(cnt,cls)
                draw_pixel(param,cls)   # the copy loop falls through into DrawSinglePixel
        else:
            n=b>>4
            if n==0: draw_pixel(b&0x0F,cls)
            else:    draw_unit(UNIT[b&0x0F],n+1,cls)
    px=[]
    upl=bw//8
    for r in range(h):
        row=[]
        for uu in range(upl):
            cur=planes[r*upl+uu]
            for bit in range(15,-1,-1):
                v=0
                for pl in range(4):
                    if cur[pl]&(1<<bit): v|=1<<pl
                row.append(v)
        px.append(row)
    tr=[]
    for r in range(h):
        row=[]
        for uu in range(upl):
            row.extend(trace[r*upl+uu])
        tr.append(row)
    return w,h,bw,px,tr,tally,pxtally

# ---------------------------------------------------------------- whole-file statistics
CMD_TALLY=collections.Counter(); PX_TALLY=collections.Counter()
EXPANDED_BYTES=0; EXPANDABLE=0
for i in range(NGFX):
    g=raw(i)
    r=expand_traced(g)
    if r is None: continue
    w,h,bw,px,tr,t,pt=r
    EXPANDABLE+=1; EXPANDED_BYTES+=bw*h
    CMD_TALLY+=t; PX_TALLY+=pt
TOTAL_COMP=sum(COMP); TOTAL_DECOMP=sum(DECOMP)
TOTAL_CMDS=sum(CMD_TALLY.values()); TOTAL_PX=sum(PX_TALLY.values())

# ---------------------------------------------------------------- the title palette (F437)
def title_palette():
    p=[0x002]*16
    p[3]=0x541; p[4]=0x421; p[5]=0x651; p[6]=0x531; p[8]=0x772; p[15]=0x700
    p[10]=0x000; p[12]=0x700
    return [st_to_rgb(c) for c in p]
TITLEPAL=title_palette()

# ---------------------------------------------------------------- the 0x90 stage, measured
def rle_stats():
    pre=0; post=0; n=0; withescape=0
    for i in range(NGFX):
        if COMP[i]==DECOMP[i]: continue
        codes,p=lzw_codes(items[i])
        pre+=len(p); post+=DECOMP[i]; n+=1
        if 0x90 in p: withescape+=1
    return n,pre,post,withescape
RLE_N,RLE_PRE,RLE_POST,RLE_WITH=rle_stats()

# ---------------------------------------------------------------- per-graphic sizes
def stages(i):
    g=raw(i); r=expand_traced(g)
    if r is None: return None
    w,h,bw,px,tr,t,pt=r
    return dict(idx=i,file=COMP[i],lzw=DECOMP[i],bitmap=bw*h,w=w,h=h,bw=bw,
                px=px,trace=tr,cmds=t,pxs=pt,ncmd=sum(t.values()))
DEMO=stages(1)          # C001_GRAPHIC_TITLE, LZW compressed, 320 x 200
