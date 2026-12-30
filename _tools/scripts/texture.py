from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage
rng=np.random.default_rng(7)
d=np.array(Image.open('/home/claude/fambizconsulting-site/assets/img/david-karofsky.jpg').convert('RGB')).astype(float)
a=np.array(Image.open('/home/claude/adam-before.jpg').convert('RGB')).astype(float)
H,W=a.shape[:2]
def blur(x,r): return ndimage.gaussian_filter(x,r)
# David texture sample: luminance high-pass from left background strip
dl=d.mean(2); dh=dl-blur(dl,6)
patch=dh[0:420,0:160]
# per-row amplitude profile of David's background (left & right strips)
prof=np.array([np.concatenate([dh[y,0:120],dh[y,620:720]]).std() for y in range(H)])
prof=ndimage.uniform_filter1d(prof,61)
prof[460:]=prof[440]  # below the shoulders David's strips aren't background; hold the value
# synthesize seamless noise with the patch's spectrum
P=patch-patch.mean(); P=P/P.std()
win=np.outer(np.hanning(P.shape[0]),np.hanning(P.shape[1]))
S=np.abs(np.fft.fftshift(np.fft.fft2(P*win)))
S=np.array(Image.fromarray(S.astype(np.float32)).resize((W,H),Image.BICUBIC))
S=ndimage.gaussian_filter(S,2)
N=np.fft.fft2(rng.standard_normal((H,W)))
T=np.real(np.fft.ifft2(N*np.fft.ifftshift(S))); T=(T-T.mean())/T.std()
# Adam background mask: near-backdrop colour, connected to the top edge
bg=np.median(a[0:40].reshape(-1,3),0)
dist=np.sqrt(((a-bg)**2).sum(2))
m=(dist<18)
lab,n=ndimage.label(m)
keep=set(lab[0][lab[0]>0])|set(lab[:,0][lab[:,0]>0])|set(lab[:,-1][lab[:,-1]>0])
m=np.isin(lab,list(keep))
m=ndimage.binary_erosion(m,iterations=2)
soft=blur(m.astype(float),2.0)
# Adam's existing texture amplitude, per row (inside mask)
al=a.mean(2); ah=al-blur(al,6)
exist=np.array([ah[y][m[y]].std() if m[y].sum()>20 else 0 for y in range(H)])
exist=ndimage.uniform_filter1d(exist,61)
add=prof.copy()
out=a+(soft*add[:,None]*T)[...,None]*(a/a.mean(2,keepdims=True))
out=out.clip(0,255).astype(np.uint8)
Image.fromarray(out).save('/home/claude/fambizconsulting-site/assets/img/adam-karofsky.jpg',quality=88,optimize=True,progressive=True)
Image.fromarray((soft*255).astype(np.uint8)).save('/home/claude/adam-mask.png')
o=out.mean(2).astype(float); oh=o-blur(o,6)
for y in (20,150,300,450): print(y,'adam now',oh[y:y+40,0:120].std().round(2),'david',dh[y:y+40,0:120].std().round(2))
print('mask coverage',m.mean().round(3))
