#!/usr/bin/env python3
"""Run a command list inside Hatari on the GEMDOS drive, return (exitcode, console)."""
import os, sys, time, subprocess, signal, struct
HERE=os.path.dirname(os.path.abspath(__file__))
HD=os.path.abspath(os.path.join(HERE,'..','hd'))
TOS='/Users/sarnau/Downloads/Hatari/TOS104US.ROM'
sys.path.insert(0,HERE)
import mkdriver

def run(cmds, timeout=120, vbls=40000):
    done=os.path.join(HD,'DONE')
    for f in (done,):
        if os.path.exists(f): os.remove(f)
    mkdriver.build(cmds, os.path.join(HD,'DRIVER.PRG'))
    cmd=['hatari','--tos',TOS,'--harddrive',HD,'--auto','C:\\DRIVER.PRG',
         '--conout','2','--sound','off','--fast-forward','on','--frameskips','8',
         '--run-vbls',str(vbls),'--log-level','fatal']
    env=dict(os.environ); env['SDL_VIDEODRIVER']='dummy'
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
    t0=time.time(); rc=None
    while time.time()-t0<timeout:
        if os.path.exists(done):
            time.sleep(0.6); break
        if p.poll() is not None: break
        time.sleep(0.25)
    if p.poll() is None:
        p.terminate()
        try: p.wait(10)
        except subprocess.TimeoutExpired: p.kill()
    out=p.stdout.read().decode('latin1','replace')
    if os.path.exists(done):
        d=open(done,'rb').read()
        rc=struct.unpack('>i',d[:4])[0] if len(d)>=4 else None
    return rc,out

if __name__=='__main__':
    rc,out=run([('C:\\MMCC.TTP','')])
    print('exit code:',rc); print(out[-3000:])
