"""internal preview only (uses flat colour swatches of the local atlas copy; output not shipped)"""
import sys
sys.argv=[sys.argv[0]]
sys.path[:0]=['/workspace/eden/showcase/perimeter-media','/workspace/eden/showcase','/workspace/eden/elevator','/workspace/eden']
import plib, numpy as np
from PIL import Image
plib.M='/tmp/vhm/'
def veh(body, wheel, wx, wy, wzs, ry=0):
    ps=[plib.P(body)]
    if wheel:
        for z in wzs:
            for sx in (-1,1): ps.append(plib.P(wheel, sx*wx, wy, z))
    return plib.merge(plib.G(ps, ry=ry))
imgs=[]
for name,(b,w,wx,wy,wzs) in {'rover':('VhRoverBody','VhRoverWheel',1.18,0.48,(1.30,-1.30)),
                             'truck':('VhTruckBody','VhTruckWheel',1.06,0.55,(1.25,-1.25)),
                             'hover':('VhHoverBody',None,0,0,())}.items():
    for rx,ry in ((20,35),(15,-145)):
        imgs.append(plib.render(veh(b,w,wx,wy,wzs),420,320,rot_x=rx,rot_y=ry))
W=Image.new('RGBA',(840,960),(40,44,52,255))
for i,im in enumerate(imgs): W.alpha_composite(im,((i%2)*420,(i//2)*320))
W.save('/workspace/eden/work/Vehicles/preview/sheet.png'); print('ok')
