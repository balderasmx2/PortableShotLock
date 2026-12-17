"""Create an original two-take continuity exercise. No external assets."""
import sys, json, tempfile, subprocess, webbrowser
from pathlib import Path
import numpy as np
import cv2 as cv
from continuity import run, digest
from measure import measure
from cadence import validate
from evidence import assemble

def draw(i, second):
    im=np.zeros((360,640,3),np.uint8)
    def color(c):return tuple(bytes.fromhex(c)[::-1])
    def rect(x,y,w,h,c):cv.rectangle(im,(x,y),(x+w,y+h),color(c),-1)
    def oval(x,y,w,h,c):cv.ellipse(im,(x,y),(w,h),0,0,360,color(c),-1,cv.LINE_AA)
    def poly(points,c):cv.fillPoly(im,[np.array(points,np.int32)],color(c),cv.LINE_AA)
    rect(0,0,640,360,'183445')
    for j in range(12):rect(j*60,0,3,360,'224454')
    rect(18,15,343,270,'0e202d')
    rect(26,23,327,250,'faaf70')
    oval(82+i,106,53,53,'ffe5a0')
    poly([(26,189),(120,132),(176,181),(278,85),(353,172),(353,275),(26,275)],'cb6560')
    poly([(26,165),(124,222),(250,153),(353,205),(353,277),(26,277)],'763957')
    rect(171,18,8,265,'142637')
    rect(18,133,341,7,'142637')
    x=405+int(7*np.sin(i/9))
    oval(x,107,76,94,'142230')
    oval(x-7,113,54,65,'cf7252')
    oval(x-14,111,49,61,'ffb384')
    oval(x+36,117,11,14,'e68858')
    oval(x+21,61,52,35,'142230')
    oval(x-29,61,33,20,'142230')
    for a in (-44,-9):oval(x+a,111,4,6,'1a2835')
    rect(x-34,143,17,3,'983f44')
    rect(x-25,157,54,56,'cf7252')
    oval(x,276,124,93,'0a656e')
    rect(x-123,265,246,68,'0a656e')
    poly([(x-36,182),(x+39,182),(x+3,277)],'fcdbba')
    poly([(x-36,178),(x-63,208),(x,252)],'159e98')
    poly([(x+36,178),(x+63,208),(x,252)],'159e98')
    rect(x,254,3,60,'154251')
    if second or not 18<=i<=30:
        poly([(x+60+int(np.sin(a*np.pi/5)*(21 if a%2==0 else 9)),250-int(np.cos(a*np.pi/5)*(21 if a%2==0 else 9))) for a in range(10)],'ffe168')
    rect(0,302,640,58,'a54f49')
    rect(0,306,640,5,'ee9268')
    oval(220,327,72,10,'743442')
    rect(178,178,32,65,'125953')
    oval(194,240,41,30,'125953')
    rect(153,241,82,77,'125953')
    oval(194,316,41,10,'125953')
    rect(159,255,70,48,'fff0cb')
    oval(194,278,15,15,'f68547')
    rect(163,229,6,22,'58aa89')
    rect(174,181,40,6,'75c2a0')
    if not second:
        rect(171,162,46,23,'e23842')
        rect(173,164,41,4,'ff895e')
        for j in range(7):rect(175+6*j,170,2,12,'ae2231')
    else:
        oval(194,181,22,8,'82d3a9')
        oval(194,181,17,5,'091e24')
    if not second and 33<=i<=45:
        rect(118,125,140,94,'f5dfa3')
        rect(118,125,140,9,'eda146')
        for k in range(3):rect(131,152+k*17,93-k*10,4,'ba7861')
    return im

def make(root):
    clips=[]
    for s in [False,True]:
        path=root/('reverse.mkv' if s else 'master.mkv')
        subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','640x360','-r','24','-i','-','-c:v','ffv1',str(path)],
            input=b''.join(draw(11 if i==12 else i,s).tobytes() for i in range(48)),check=True)
        clips.append(path)
    return clips

def main(args):
    root=Path(__file__).resolve().parent/'runs'
    root.mkdir(exist_ok=True)
    paths=list(map(Path,args)) if args else make(Path(tempfile.mkdtemp(dir=root,prefix='set-')))
    folder=run(root,paths)
    t=json.loads((folder/'trace.json').read_text())
    if t['errors'] or any(len(c['pts'])<3 for c in t['clips']):raise SystemExit('Check trace.json. Need 3+ frames per take.')
    measure(folder)
    validate(folder)
    if not args:
        (folder/'exercise.flag').touch()
        cards=[dict(category='Wardrobe',title='Does the jacket match?',body='Follow the chest detail within the master. Check intervening frames before calling a change.',points=[['V01',i,[429,220,72,62]] for i in [6,24,32]],track=['V01',6,0,47,[443,227,49,48]]),
               dict(category='Prop',title='Can we cut on the bottle?',body='Compare the last clear view, an intervening frame and the next take. Is uninterrupted time established?',points=[[c,i,[156,144,80,70]] for c,i in [('V01',32),('V01',39),('V02',0)]])]
        (folder/'cards.json').write_text(json.dumps(cards))
    assemble(folder)
    pins={c['id']:[digest(p) for p in sorted((folder/c['id']).glob('*.jpg'))] for c in t['clips']}
    pins['review']=digest(folder/'review.json')
    (folder/'preview_hashes.json').write_text(json.dumps(pins))
    print('Run ./go',folder.name,'in Portable Computer Local and follow the brief.')
    print((folder/'index.html').as_uri())
    if sys.stdout.isatty():webbrowser.open((folder/'index.html').as_uri())
if __name__=='__main__':main(sys.argv[1:])
