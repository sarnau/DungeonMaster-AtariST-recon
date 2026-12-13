import struct,sys
def parse(path):
    d=open(path,'rb').read()
    assert d[:4]==b'RSY\0', d[:4]
    ver,tool,res,ntr,rev,res2=struct.unpack('<HHHBBI',d[4:16])
    off=16; tracks=[]
    for i in range(ntr):
        t0=off
        blockSize,fuzzySize,scount,flags,tlen,tnum,ttype=struct.unpack('<IIHHHBB',d[off:off+16])
        off+=16
        secs=[]
        if flags & 1:
            for s in range(scount):
                do,bp,rt,it,ih,isec,isz,crc,ff,r=struct.unpack('<IHHBBBBHBB',d[off:off+16]); off+=16
                secs.append(dict(dataoff=do,bit=bp,rt=rt,track=it,head=ih,sector=isec,size=isz,crc=crc,fdc=ff))
        fuzzy=d[off:off+fuzzySize]; off+=fuzzySize
        data=d[t0+16+ (16*scount if flags&1 else 0) + fuzzySize : t0+blockSize]
        base=off
        tracks.append(dict(num=tnum&0x7f,side=(tnum>>7)&1,flags=flags,secs=secs,fuzzy=fuzzy,base=base,raw=d,blockend=t0+blockSize))
        off=t0+blockSize
    return tracks
if __name__=='__main__':
    tr=parse(sys.argv[1])
    for t in tr:
        if t['num']==0 and t['side']==0:
            print("track0 side0 flags=%04X sectors=%d fuzzy=%d"%(t['flags'],len(t['secs']),len(t['fuzzy'])))
            for s in t['secs']:
                print("  id t%d h%d s%-3d sz%d fdc=%02X off=%d"%(s['track'],s['head'],s['sector'],s['size'],s['fdc'],s['dataoff']))
            for s in t['secs']:
                if s['sector'] in (7,247):
                    d=t['raw'][t['base']+s['dataoff']:t['base']+s['dataoff']+512]
                    print("\n--- sector %d ---"%s['sector'])
                    print(" first 16:",d[:16])
                    print(" [510:512]:",d[510:512])
                    vals=sorted(set(d[20:509]))
                    print(" distinct values in [20,509):",[hex(v) for v in vals])
                    print(" count 0xE8:",sum(1 for b in d[20:509] if b==0xE8),"of",509-20)
            break
