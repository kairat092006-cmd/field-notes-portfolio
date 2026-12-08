"""Dependency-free checks for all 28 generated portfolio pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, re, sys

SITE=Path(__file__).resolve().parents[1]/'site'
LOCALES=('en','ru','kk','de')
ROUTES=('home','education','learning','interests','projects','future','contact')
PROFILE='https://github.com/kairat092006-cmd'
def pagefile(lang,route):
    return (SITE if lang=='en' else SITE/lang)/(('index' if route=='home' else route)+'.html')
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.body=path.read_text(encoding='utf-8')
        self.nodes=[]
        self.feed(self.body)
    def handle_starttag(self,tag,attrs):self.nodes.append((tag,dict(attrs)))
    def get(self,tag):return [a for t,a in self.nodes if t==tag]
def split(url):return urlsplit(url)
def local(path,url):
    u=unquote(split(url).path)
    target=(SITE/u.lstrip('/') if u.startswith('/') else path.parent/u).resolve() if u else path
    return target/'index.html' if target.is_dir() else target
pages={(l,r):Page(pagefile(l,r)) for l in LOCALES for r in ROUTES}
ids={pagefile(l,r):[a['id'] for _,a in p.nodes if 'id' in a] for (l,r),p in pages.items()}
out=[]
def check(s,c,t):out.append({'id':s,'status':'PASS' if c else 'FAIL','detail':t})
titles=[]; desc=[]
for (lang,route),p in pages.items():
    prefix=f'{lang}/{route}'
    path=pagefile(lang,route)
    def ck(i,c,t):check(prefix+'/'+i,c,t)
    ck('01',p.get('html')[0].get('lang')==lang and '�' not in p.body and any(a.get('charset','').lower()=='utf-8' for a in p.get('meta')),'Correct language and UTF-8.')
    title=re.findall(r'<title>(.*?)</title>',p.body,re.S)
    d=[a.get('content','') for a in p.get('meta') if a.get('name')=='description']
    ck('02',len(title)==len(d)==1 and bool(title[0].strip()) and bool(d[0].strip()),'Title and description present.')
    titles.extend(title);desc.extend(d)
    item_ids=ids[path]
    ck('03',{'main','top',route}<=set(item_ids) and len(item_ids)==len(set(item_ids)),'Stable page section and unique anchors.')
    ck('04',len(p.get('h1'))==len(p.get('main'))==1 and len(p.get('nav'))>=2 and all(a.get('alt') is not None for a in p.get('img')),'One main, one H1, navigation landmarks, and image alts.')
    anchors=[a.get('href','') for a in p.get('a')]
    bad=[]
    for href in anchors:
        u=split(href)
        if u.scheme or u.netloc:continue
        dst=local(path,href)
        if not dst.is_file() or (u.fragment and dst in ids and unquote(u.fragment) not in ids[dst]):bad.append(href)
    ck('05',not bad,'All internal destinations resolve.' if not bad else str(bad))
    switches={a.get('hreflang'):local(path,a.get('href','')) for a in p.get('a') if a.get('hreflang')}
    alts={a.get('hreflang'):local(path,a.get('href','')) for a in p.get('link') if a.get('rel')=='alternate'}
    expected={l:pagefile(l,route) for l in LOCALES}
    ck('06',switches==alts==expected,'All locale links and hreflang alternates go to the equivalent page.')
    nav={local(path,a.get('href','')) for a in p.get('a') if a.get('href','').startswith('./') and not a.get('hreflang')}
    curr=[a for a in p.get('a') if a.get('aria-current')=='page']
    ck('07',{pagefile(lang,r) for r in ROUTES}<=nav and len(curr)==2 and all(local(path,a.get('href',''))==path for a in curr),'Native page nav includes every section and two accurate current-page markers.')
    assets=[a[k] for t,a in p.nodes for k in (['src'] if t in {'script','img','iframe','source'} else ['href'] if t=='link' and a.get('rel') in {'stylesheet','icon'} else []) if k in a]
    missing=[a for a in assets if split(a).scheme or split(a).netloc or not local(path,a).is_file()]
    count=len(p.body.encode())+sum(local(path,a).stat().st_size for a in set(assets) if a not in missing)
    ck('08',not missing and count<(550000 if route=='interests' else 150000),f'All assets local; total {count:,} bytes (limit {550000 if route=="interests" else 150000:,}).')
    extern={href for href in anchors if split(href).scheme or split(href).netloc}
    ck('09',not any(p.get(t) for t in ['form','input','iframe']) and extern==({PROFILE} if route=='contact' else set()),'No form/input/frame. Contact has approved profile route only.')
    ck('10',p.body.count('class="note"')==2,'Two translated reading notes on this page.')
    if route=='interests':
        readings=re.findall(r'<p class="art-reading">(.+?)</p>',p.body)
        ck('13',len(set(readings))==4 and all(len(t.split())>=25 for t in readings),'All four drawings have substantial, distinct close readings.')
        imgs=[a for a in p.get('img') if 'kairat-artwork' in a.get('src','')]
        ck('11',len(imgs)==4 and all(a.get('alt') and a.get('loading')=='lazy' for a in imgs) and len({a['alt'] for a in imgs})==4,'Four independently labeled, lazy-loaded gallery images.')
        ck('12',len([a for a in p.get('button') if a.get('aria-label') and a.get('aria-controls')=='gallery-track'])==2,'Both gallery buttons have translated accessible labels.')
check('global/01',len(titles)==len(set(titles))==len(desc)==len(set(desc))==len(LOCALES)*len(ROUTES),'Distinct titles and descriptions for all 28 documents.')
texts='\n'.join(p.read_text(encoding='utf-8') for p in SITE.rglob('*') if p.suffix in {'.html','.css','.js','.svg'})
danger=re.search(r'\b\d{2}B\d{6}\b|[\w.+-]+@[\w.-]+\.[A-Z]{2,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}',texts,re.I)
check('global/02',not danger,'No student-ID, email or key-pattern match in shipped text.')
scripts='\n'.join(p.read_text(encoding='utf-8') for p in SITE.rglob('*.js'))
check('global/03',not re.search(r'\b(?:localStorage|sessionStorage|indexedDB|fetch|XMLHttpRequest)\b|document\.cookie',scripts),'No storage, cookies or HTTP calls in shipped JS.')
style=(SITE/'assets/site.css').read_text()
check('global/04','prefers-reduced-motion' in style and 'view-transition' in style and 'page-slide-in' in style,'Cross-document and fallback slide CSS with reduced-motion handling.')
if '--json' in sys.argv:print(json.dumps(out,ensure_ascii=False,indent=2))
else:
    for i in out:print(i['id'],i['status'],i['detail'])
    print(f"{sum(i['status']=='PASS' for i in out)}/{len(out)} checks pass.")
raise SystemExit(any(i['status']=='FAIL' for i in out))
