from pathlib import Path
import re, urllib.request, urllib.parse, concurrent.futures, time

for slug in ['vyntform','westmere-elevens','orvequin']:
    origin='https://'+slug+'.mohammad-ham-8470.chatgpt.site/'
    root=Path('public')/slug
    seen=set()
    todo={'index.html'}
    def fetch(name):
        url=origin+('' if name=='index.html' else name)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url,timeout=20) as r:
                    if not r.url.startswith(origin): raise ValueError('Redirected to '+urllib.parse.urlsplit(r.url).hostname)
                    data=r.read()
                    if name!='index.html' and 'text/html' in r.headers.get('Content-Type',''): raise ValueError('HTML fallback')
                break
            except Exception as e:
                if attempt==2:
                    print('Missing',slug,name,str(e),flush=True)
                    return set()
                time.sleep(1)
        dest=root/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.suffix not in ['.html','.js','.css','.mjs','.json']:
            dest.write_bytes(data)
            return set()
        s=data.decode('utf8').replace(origin,'/website-demos/'+slug+'/')
        if name=='index.html':
            print(slug,'HTML',len(s),re.findall('<title[^>]*>(.*?)</title>',s,re.I),flush=True)
            if slug.split('-')[0] not in s.lower(): return set()
        paths=set()
        for ref in re.findall(r'''(?:["'\x60(=\s])([./\w@-]+\.(?:webp|png|jpe?g|avif|svg|ico|gif|woff2?|ttf|otf|css|m?js|mp[34]|webm|ogg|wav|json|glb|bin|hdr|wasm|ktx2))(?=[?#"'\x60)\s,])''',s,re.I):
            ref=ref.removeprefix('/website-demos/'+slug+'/')
            p=urllib.parse.urljoin('/'+name,ref).lstrip('/')
            if '..' not in p and not p.startswith(('_next/','cdn-cgi/','__')): paths.add(p)
        for line in s.splitlines():
            if re.search(r'\.(webp|jpg|png|avif|mp4)',line) and ('padStart' in line or '$'+'{' in line or '+' in line): print('Pattern',slug,line.strip()[:220])
        s=re.sub(r'''(["'\x60(])/(?!/|website-demos/)''',lambda m:m[1]+'/website-demos/'+slug+'/',s)
        dest.write_text(s)
        return paths
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        while todo and len(seen)<400:
            seen.update(todo)
            todo=set().union(*pool.map(fetch,sorted(todo)))-seen
    print('Collected',slug,len(list(root.rglob('*'))),sorted(seen),flush=True)
    if not (root/'index.html').exists(): print('::warning::No public HTML for '+slug)
if len(list(Path('public').glob('*/index.html')))<2: raise SystemExit('No additional sites retrieved')
