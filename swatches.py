"""Measure two fixed color regions in the supplied synthetic exercise only."""
import hashlib
import cv2 as cv
import numpy as np

def spans(mask,pts):
    starts=[i for i,v in enumerate(mask) if v and (not i or not mask[i-1])]
    ends=[i for i,v in enumerate(mask) if v and (i+1==len(mask) or not mask[i+1])]
    return [dict(first=a,last=b,start_s=pts[a],last_sample_s=pts[b]) for a,b in zip(starts,ends)]

def measure_colors(root,data):
    out={}
    for c,v in data['clips'].items():
        yellow=[];red=[]
        for i in range(len(v['pts'])):
            raw=(root/c/f'{i:05d}.jpg').read_bytes()
            if 'pins' in data and hashlib.sha256(raw).hexdigest()!=data['pins'][c][i]:raise ValueError('Preview changed')
            im=cv.imdecode(np.frombuffer(raw,np.uint8),1)
            if im is None or im.shape[:2]!=(360,640):raise ValueError('Invalid demo image')
            b,g,r=cv.split(im[220:282,429:501])
            yellow.append(int(np.sum((r>190)&(g>160)&(b<145))))
            b,g,r=cv.split(im[162:185,171:217])
            red.append(int(np.sum((r>210)&(g<90)&(b<100))))
        out[c]={label:spans([n>=100 for n in values],v['pts']) for label,values in [('yellow_chest',yellow),('red_neck',red)]}
    return out
