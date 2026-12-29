"""Starts the game on a hidden screen with a real pointer: moves the mouse, clicks, and compares the pictures. python3 tools/mouse_test.py out.png [program]"""
import os,sys,time,subprocess as S
out=sys.argv[1]; prog=sys.argv[2:] or ['/home/claude/tools/godot/Godot_v4.8-stable_linux.x86_64','--path','game']; D=':91'; x=S.Popen(['Xvfb',D,'-screen','0','640x360x24'],stdout=S.DEVNULL,stderr=S.DEVNULL); time.sleep(2)
e=dict(os.environ,DISPLAY=D,ZONE=os.environ.get('ZONE','none'),HOME='/tmp/mt'); os.makedirs('/tmp/mt',exist_ok=True); os.environ['DISPLAY']=D
g=S.Popen(prog+['--audio-driver','Dummy'],env=e,stdout=open('/tmp/mt/log','w'),stderr=S.STDOUT)
from Xlib import X,display; from Xlib.ext import xtest
d=display.Display()
def pic(n): S.run(['ffmpeg','-loglevel','error','-y','-f','x11grab','-video_size','640x360','-i',D,'-frames:v','1',f'/tmp/mt/{n}.png'])
def move(dx,dy=0):
    for i in range(12): xtest.fake_input(d,X.MotionNotify,detail=1,x=dx,y=dy); d.sync(); time.sleep(.25)
time.sleep(float(os.environ.get('LOAD','170'))); pic('a'); move(25); time.sleep(8); pic('b'); xtest.fake_input(d,X.ButtonPress,1); d.sync(); time.sleep(2.5); xtest.fake_input(d,X.ButtonRelease,1); d.sync()
for i in range(12): pic(f'c{i}'); time.sleep(.35)
g.terminate(); x.terminate(); S.run(['montage','/tmp/mt/a.png','/tmp/mt/b.png',*[f'/tmp/mt/c{i}.png' for i in range(12)],'-resize','50%','-tile','7x','-geometry','+2+2',out])
