import math
def ring(labels, colors, center_word, ident):
    cx=cy=160; R=128; r=78; m=(R+r)/2; tip=9; gap=1.5
    n=len(labels); seg=360/n; parts=[]
    def P(a,rad): t=math.radians(a-90); return (cx+rad*math.cos(t), cy+rad*math.sin(t))
    for i,(lab,col) in enumerate(zip(labels,colors)):
        a0=i*seg+gap; a1=(i+1)*seg-gap
        o0=P(a0,R); o1=P(a1,R); i1=P(a1,r); i0=P(a0,r)
        t1=P(a1+tip,m); n0=P(a0+tip,m)
        d=(f'M{o0[0]:.1f} {o0[1]:.1f} A{R} {R} 0 0 1 {o1[0]:.1f} {o1[1]:.1f} L{t1[0]:.1f} {t1[1]:.1f} L{i1[0]:.1f} {i1[1]:.1f} '
           f'A{r} {r} 0 0 0 {i0[0]:.1f} {i0[1]:.1f} L{n0[0]:.1f} {n0[1]:.1f} Z')
        parts.append(f'<path d="{d}" fill="{col}"/>')
        mid=(a0+a1)/2+tip/2; x,y=P(mid,m)
        rot=mid if not (90<mid<270) else mid+180
        parts.append(f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({rot:.1f} {x:.1f} {y:.1f})" text-anchor="middle" dominant-baseline="central">{i+1}. {lab}</text>')
    parts.append(f'<text class="art-ring__mid" x="{cx}" y="{cy}" text-anchor="middle" dominant-baseline="central">{center_word}</text>')
    return f'<svg class="art-ring" viewBox="0 0 320 320" role="img" aria-labelledby="{ident}">'+''.join(parts)+'</svg>'
RED=['#D9584A','#C94A3D','#B83E32','#A3342A','#8C2B23']
GREEN=['#4E9A68','#418B5B','#357C4F','#2B6D44','#225E3A']
def figure():
    esc=ring(['Issue','Communicate','React','Frustrate','Escalate'],RED,'Escalation','ring-esc')
    val=ring(['Issue','Communicate','Validate','Respond','Discuss'],GREEN,'Dialogue','ring-val')
    return ('<figure class="art-fig">\n<figcaption class="art-fig__cap">Keys to effective communication</figcaption>\n<div class="art-fig__pair">'
      f'<div class="art-cycle art-cycle--esc"><p class="art-cycle__label" id="ring-esc">When no one feels heard<span class="sr-only">: issue, communicate, react, frustrate, escalate</span></p>{esc}</div>'
      f'<div class="art-cycle art-cycle--val"><p class="art-cycle__label" id="ring-val">When each side is validated<span class="sr-only">: issue, communicate, validate, respond, discuss</span></p>{val}</div>'
      '</div>\n</figure>')
