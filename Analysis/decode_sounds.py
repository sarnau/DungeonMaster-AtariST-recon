import sys,os,struct,wave
sys.path.insert(0,"../decomp/tools")
import dmgfx
SRC="DM v1.2 English"
items,st,un=dmgfx.read_dat(os.path.join(SRC,"files","GRAPHICS.DAT"))
def raw(i):
    return bytes(dmgfx.lzw_decompress(items[i],un[i])) if st[i]!=un[i] else bytes(items[i])
def decode(g):
    """4-bit PCM with an RLE escape, exactly as E061 plays it.
       nibbles MSB-first from byte 2 on; nibble 0 introduces a base-8
       continuation-coded run length v, and holds the previous amplitude
       for v+3 output ticks."""
    want=struct.unpack_from('>H',g,0)[0]
    nib=[]
    for b in g[2:]:
        nib.append(b>>4); nib.append(b&0xF)
    out=[]; i=0; prev=0
    while i<len(nib) and len(out)<want:
        s=nib[i]; i+=1
        if s:
            out.append(s); prev=s
        else:
            v=0
            while i<len(nib):
                n=nib[i]; i+=1
                v=(v<<3)|(n&7)
                if not (n&8): break
            out.extend([prev]*(v+3))
    return want,out,i
print("%-5s %8s %8s %8s %6s"%("gfx","hdr","decoded","nibbles","match"))
ok=0
for i in list(range(533,538))+list(range(539,548))+list(range(549,556)):
    g=raw(i); want,out,used=decode(g)
    m = len(out)==want
    ok+=m
    print("%-5d %8d %8d %8d %6s"%(i,want,len(out),used,"yes" if m else "NO"))
print("exact matches: %d / 21"%ok)

# ---- rebuild the table and re-export the WAVs with the runs expanded ----
import csv
g562=raw(562)
SND=[]
for k in range(22):
    o=58+8*k
    gi=struct.unpack_from('>H',g562,o)[0]
    _,period,priority,_,loud,soft=struct.unpack_from('>BBBBBB',g562,o+2)
    SND.append(dict(index=k,graphic=gi,period=period,priority=priority,loud=loud,soft=soft))
old={int(r['index']):r for r in csv.DictReader(open(os.path.join(SRC,"sounds.csv")))}
AMP=[0.0]+[2**((s-15)/2.0) for s in range(1,16)]
w=csv.writer(open("sounds_v2.csv","w",newline=''))
w.writerow(["index","name","graphic","storedBytes","nibbles","playbackSamples","period","rateHz","seconds","priority","loudDistance","softDistance","runExpansion","usedByCreatures"])
for s in SND:
    g=raw(s['graphic']); want,out,used=decode(g)
    rate=2457600.0/(4*s['period'])
    nm=old[s['index']]['name']; cre=old[s['index']]['usedByCreatures']
    w.writerow([s['index'],nm,s['graphic'],len(g)-2,(len(g)-2)*2,want,s['period'],round(rate),
                round(want/rate,3),s['priority'],s['loud'],s['soft'],round(want/((len(g)-2)*2),3),cre])
    fn=os.path.join(SRC,"sounds","%02d_%s_g%d.wav"%(s['index'],
        "".join(c.lower() if c.isalnum() else "_" for c in nm)[:34].strip("_"),s['graphic']))
    data=bytes(max(0,min(255,int(128+127*AMP[v]))) for v in out)
    wf=wave.open(fn,'wb'); wf.setnchannels(1); wf.setsampwidth(1); wf.setframerate(int(round(rate)))
    wf.writeframes(data); wf.close()
print()
print(open("sounds_v2.csv").read())
