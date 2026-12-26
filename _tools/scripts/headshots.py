import numpy as np
from PIL import Image, ImageEnhance
SRC='/home/claude/photos'
W,H=720,900; IO=124.1; EYE_Y=2.35*IO
P={ # eye centre (x,y) and interocular distance in source pixels, measured from gridded images
 'david-karofsky': dict(cx=450, ey=358, io=140),
 'adam-karofsky':  dict(cx=500, ey=207, io=110),
}
def frame(name):
    p=P[name]; im=Image.open(f'{SRC}/{name}.jpg').convert('RGB')
    s=IO/p['io']; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    cx,ey=p['cx']*s,p['ey']*s
    left=round(cx-W/2); top=round(ey-EYE_Y)
    a=np.asarray(im)
    # pad by edge-replication where the crop runs past the photo (plain backdrop only)
    pt=max(0,-top); pl=max(0,-left); pr=max(0,left+W-im.width); pb=max(0,top+H-im.height)
    if pt or pl or pr or pb:
        a=np.pad(a,((pt,pb),(pl,pr),(0,0)),mode='edge').astype(np.float32)
        if pt:
            # smooth backdrop above the photo: flat mean colour of the photo's top rows,
            # feathered into the first rows of the real photo so there's no seam or streaks
            flat=a[pt:pt+15].reshape(-1,3).mean(0)
            a[:pt]=flat
            F=40
            w=np.linspace(1,0,F)[:,None,None]
            a[pt:pt+F]=w*flat+(1-w)*a[pt:pt+F]
    a=a[top+pt:top+pt+H, left+pl:left+pl+W]
    return a.astype(np.float32), dict(pad_top=pt,pad_left=pl,pad_right=pr,pad_bottom=pb)
def stats(a,name):
    bg=np.concatenate([a[10:60,10:60].reshape(-1,3),a[10:60,-60:-10].reshape(-1,3)]).mean(0)
    sk=a[int(EYE_Y+0.4*IO):int(EYE_Y+1.1*IO), int(W/2-1.0*IO):int(W/2-0.4*IO)].reshape(-1,3).mean(0)
    print(name,'bg',bg.round(1),'skin',sk.round(1))
    return bg,sk
if __name__=='__main__':
    for n in P:
        a,pad=frame(n); print(n,pad); stats(a,n)
        Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{SRC}/{n}_framed.png')
