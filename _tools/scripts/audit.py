import glob,re,os,html
os.chdir('/home/claude/fambizconsulting-site')
pages=sorted(p for p in glob.glob('**/index.html',recursive=True))+['404.html']
links=set(); missing=[]
red=open('_redirects').read()
sitemap=open('sitemap.xml').read()
for p in pages:
    s=open(p).read()
    t=re.search(r'<title>(.*?)</title>',s).group(1)
    d=re.search(r'<meta name="description" content="([^"]*)"',s)
    og=re.search(r'og:image',s)
    words=len(re.sub(r'<[^>]+>',' ',re.search(r'<main.*?</main>',s,re.S).group(0)).split())
    url='/'+p.replace('index.html','')
    insm = url in sitemap or ('https://fambizconsulting.com'+url) in sitemap
    imgs_noalt=len(re.findall(r'<img(?![^>]*alt=)[^>]*>',s))
    print(f"{url:38} words={words:5} title={len(t):3} desc={len(d.group(1)) if d else 0:3} sitemap={insm} noalt={imgs_noalt}")
    for h in re.findall(r'href="(/[^"#?]*)',s):
        if h.startswith('/assets'): 
            if not os.path.exists(h[1:]): missing.append((p,h))
            continue
        f=h[1:]+('index.html' if h.endswith('/') else '')
        if not (os.path.exists(f) or os.path.exists(h[1:]) or re.search(r'^'+re.escape(h)+r'\s',red,re.M)): missing.append((p,h))
    for src in re.findall(r'src="(/assets[^"?]*)',s):
        if not os.path.exists(src[1:]): missing.append((p,src))
print('broken:',sorted(set(missing)))
for f in sorted(glob.glob('assets/img/*')): 
    sz=os.path.getsize(f)
    if sz>200000: print('big',f,sz//1024,'KB')
