#!/usr/bin/env python3
import os,sys,time,subprocess,struct
HERE=os.path.dirname(os.path.abspath(__file__))
HD=os.path.abspath(os.path.join(HERE,'..','hd2'))
TOS='/Users/sarnau/Downloads/Hatari/TOS104US.ROM'
sys.path.insert(0,HERE); import mkdriver
done=os.path.join(HD,'DONE')
if os.path.exists(done): os.remove(done)
mkdriver.build([('C:\\PCOMMAND.PRG','')], os.path.join(HD,'DRIVER.PRG'))
cmd=['hatari','--tos',TOS,'--harddrive',HD,'--auto','C:\\DRIVER.PRG',
     '--conout','2','--sound','off','--fast-forward','on','--frameskips','10',
     '--run-vbls','5000000','--log-level','fatal']
env=dict(os.environ); env['SDL_VIDEODRIVER']='dummy'
log=open('/tmp/build_engine.log','wb')
p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env)
print("hatari pid",p.pid)
t0=time.time()
while time.time()-t0 < 3600:
    if os.path.exists(done): time.sleep(2); break
    if p.poll() is not None: break
    time.sleep(5)
if p.poll() is None:
    p.terminate()
    try: p.wait(15)
    except subprocess.TimeoutExpired: p.kill()
log.close()
print("elapsed %.1f s"%(time.time()-t0), "DONE marker:",os.path.exists(done))
