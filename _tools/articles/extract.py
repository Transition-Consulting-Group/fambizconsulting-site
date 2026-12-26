import pymupdf, re, glob, os, sys
def lines_of(page):
    out=[]
    d=page.get_text('dict')
    for b in d['blocks']:
        if b.get('type')!=0: continue
        for l in b['lines']:
            spans=[s for s in l['spans'] if s['text'].strip()]
            if not spans: continue
            txt=''.join(s['text'] for s in l['spans'])
            x0,y0,x1,y1=l['bbox']
            size=max(s['size'] for s in spans)
            bold=all(('Bold' in s['font'] or 'Semibold' in s['font'] or s['flags']&16) for s in spans)
            out.append(dict(x0=x0,y0=y0,x1=x1,y1=y1,t=txt,size=size,bold=bold,font=spans[0]['font']))
    return out
def extract(path):
    doc=pymupdf.open(path); title=[]; body=[]
    for pno,p in enumerate(doc):
        L=lines_of(p)
        L=[l for l in L if l['y0']<745]
        if pno==0:
            title=[l for l in L if l['size']>14 and l['y0']<230]
            L=[l for l in L if l not in title]
        L=[l for l in L if not re.search(r'For more tips|from David and Paul|fambizconsulting\.com|Out of respect for their clients|personal facts of their clients|Karofskys have altered',l['t'],re.I)]
        left=sorted([l for l in L if l['x0']<300],key=lambda l:(l['y0'],l['x0']))
        right=sorted([l for l in L if l['x0']>=300],key=lambda l:(l['y0'],l['x0']))
        for col in (left,right):
            prev=None
            for l in col:
                gap = (l['y0']-prev['y1']) if prev else 99
                body.append((gap,l)); prev=l
    # paragraphs
    paras=[]; cur=''
    for gap,l in body:
        t=l['t'].replace('\t',' ').strip()
        newp = gap>12 or re.match(r'^\d+\.\s',t) or (l['bold'] and l['size']>9.5)
        if newp and cur: paras.append(cur); cur=''
        if cur.endswith('-') and not cur.endswith(' -'): cur=cur[:-1]+t
        else: cur=(cur+' '+t).strip()
    if cur: paras.append(cur)
    tt=' '.join(l['t'].strip() for l in sorted(title,key=lambda l:l['y0']))
    return tt, paras, [ (l['t'],round(l['size'],1),l['bold']) for g,l in body if l['bold'] or l['size']>11]
for f in sorted(glob.glob('/home/claude/fambizconsulting-site/_tools/articles/pdf/*.pdf')):
    t,ps,odd=extract(f)
    slug=os.path.basename(f)[:-4]
    open(f'/home/claude/fambizconsulting-site/_tools/articles/md/{slug}.txt','w').write('# '+t+'\n\n'+'\n\n'.join(ps)+'\n')
    print(slug,'|',t,'|',len(ps),'paras', sum(len(p.split()) for p in ps),'words | odd:',odd[:6])
