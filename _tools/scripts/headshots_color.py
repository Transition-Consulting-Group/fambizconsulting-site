import numpy as np, sys
sys.path.insert(0,'/home/claude/fambizconsulting-site/_tools/scripts')
from headshots import frame, P, W, H, IO, EYE_Y, SRC
from PIL import Image, ImageEnhance
TARGET_BG=np.array([242,238,231],np.float32)
def forehead(a):
    return a[int(EYE_Y-0.9*IO):int(EYE_Y-0.45*IO), int(W/2-0.5*IO):int(W/2+0.5*IO)].reshape(-1,3).mean(0)
def bgmean(a):
    return np.concatenate([a[10:60,10:60].reshape(-1,3),a[10:60,-60:-10].reshape(-1,3)]).mean(0)
SETTINGS={'david-karofsky':dict(gamma=1.10,sat=0.86),'adam-karofsky':dict(gamma=0.96,sat=1.02)}
out={}
for n in P:
    a,_=frame(n)
    print(n,'before bg',bgmean(a).round(1),'forehead',forehead(a).round(1))
    st=SETTINGS[n]
    # midtone gamma (keeps white and black points)
    a=255*np.power(a/255,st['gamma'])
    # saturation
    im=ImageEnhance.Color(Image.fromarray(a.clip(0,255).astype('uint8'))).enhance(st['sat'])
    a=np.asarray(im).astype(np.float32)
    # white balance: per-channel gain so the backdrop lands on the warm target
    a=a*(TARGET_BG/bgmean(a))
    a=a.clip(0,255)
    print(n,'after  bg',bgmean(a).round(1),'forehead',forehead(a).round(1))
    out[n]=a.astype('uint8')
    Image.fromarray(out[n]).save(f'{SRC}/{n}_final.jpg',quality=88,optimize=True,progressive=True)
c=Image.new('RGB',(1460,900),(251,248,243)); c.paste(Image.fromarray(out['david-karofsky']),(0,0)); c.paste(Image.fromarray(out['adam-karofsky']),(740,0))
c.resize((730,450)).save(f'{SRC}/final_pair.png')
