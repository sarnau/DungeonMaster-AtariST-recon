import struct, sys, hashlib

TRK_SECT=0x01; TRK_PROT=0x20; TRK_IMAGE=0x40; TRK_SYNC=0x80
SEC_VARTIME=0x01   # in fdc_flags bit0 => variable timing record present
SEC_FUZZY=0x80

class Sector:
    pass
class Track:
    pass

def parse(path):
    d=open(path,'rb').read()
    magic,ver,tool,resv,ntrk,rev,resv2 = struct.unpack_from('<4sHHHBBI',d,0)
    assert magic==b'RSY\0'
    hdr=dict(magic=magic,version=ver,tool=tool,reserved=resv,ntracks=ntrk,revision=rev,reserved2=resv2,filesize=len(d))
    off=16
    tracks=[]
    for i in range(ntrk):
        base=off
        recsz,fuzsz,nsec,flags,tlen,tnum,ttype = struct.unpack_from('<IIHHHBB',d,off)
        t=Track()
        t.offset=base; t.recsize=recsz; t.fuzzysize=fuzsz; t.nsec=nsec
        t.flags=flags; t.tracklen=tlen; t.track=tnum&0x7f; t.side=(tnum>>7)&1
        t.ttype=ttype; t.sectors=[]; t.trackimage=None; t.syncpos=None; t.fuzzy=None
        p=off+16
        if flags & TRK_SECT:
            for s in range(nsec):
                doff,bitpos,rtime,idtr,idhd,idsc,idsz,idcrc,fdcf,rsv = struct.unpack_from('<IHHBBBBHBB',d,p)
                sec=Sector()
                sec.dataoffset=doff; sec.bitpos=bitpos; sec.readtime=rtime
                sec.id=(idtr,idhd,idsc,idsz); sec.crc=struct.unpack_from('>H',d,p+12)[0]
                sec.fdcflags=fdcf; sec.reserved=rsv; sec.timing=None
                t.sectors.append(sec)
                p+=16
        if fuzsz:
            t.fuzzy=d[p:p+fuzsz]; p+=fuzsz
        t.trackdata_off=p
        if flags & TRK_IMAGE:
            if flags & TRK_SYNC:
                t.syncpos=struct.unpack_from('<H',d,p)[0]; p+=2
            tisize=struct.unpack_from('<H',d,p)[0]; p+=2
            t.trackimage=d[p:p+tisize]; p+=tisize
        if flags & TRK_SECT:
            secdata=t.trackdata_off
            for sec in t.sectors:
                n = 128<<(sec.id[3]&3) if sec.id[3]<=3 else 128<<sec.id[3]
                sec.size=n
                if sec.fdcflags & 0x10:  # RNF / no data
                    sec.data=None
                else:
                    sec.data=d[secdata+sec.dataoffset: secdata+sec.dataoffset+n]
            # advance past sector data: max offset+size
            end=p
            for sec in t.sectors:
                if sec.data is not None:
                    end=max(end, secdata+sec.dataoffset+sec.size)
            p=end
            # timing block
            if any(s.fdcflags & SEC_VARTIME for s in t.sectors):
                if p+4<=base+recsz:
                    tflags,tsize=struct.unpack_from('<HH',d,p)
                    t.timing_hdr=(tflags,tsize)
                    tp=p+4
                    for sec in t.sectors:
                        if sec.fdcflags & SEC_VARTIME:
                            cnt=sec.size//16
                            sec.timing=[struct.unpack_from('>H',d,tp+2*k)[0] for k in range(cnt)]
                            tp+=2*cnt
                    p=tp
        if (not (flags & TRK_SECT)) and nsec:
            # implicit standard sectors: raw data follows the header
            t.sectors=[]
            for k in range(nsec):
                sec=Sector(); sec.id=(t.track,t.side,k+1,2); sec.size=512
                sec.dataoffset=k*512; sec.bitpos=0; sec.readtime=0; sec.crc=0
                sec.fdcflags=0; sec.reserved=0; sec.timing=None
                sec.data=d[t.trackdata_off+k*512: t.trackdata_off+(k+1)*512]
                t.sectors.append(sec)
            p=t.trackdata_off+nsec*512
        t.slack=base+recsz-p
        tracks.append(t)
        off=base+recsz
    return hdr,tracks,d,off

if __name__=='__main__':
    hdr,tracks,d,end=parse(sys.argv[1])
    print(hdr, 'parsed_end',end)
