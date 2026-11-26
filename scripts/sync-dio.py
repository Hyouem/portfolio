"""Public DIO links only; never sends login, cookies or credentials. Keeps existing entries."""
import concurrent.futures, html, json, os, re, subprocess, tempfile, unicodedata
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent.parent
PROFILE='https://www.dio.me/users/hyouem'
CERT_RE=re.compile(r'https://(?:hermes\.dio\.me|hermes\.digitalinnovation\.one)/certificates/([A-Z0-9]{8,16})\.pdf',re.I)
GENERIC={'abrir certificado dio','certificado dio','view credential','open certificate',''}
def fold(s): return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))
def normalize_html(s): return html.unescape(s).replace('\\/','/').replace('\\u002F','/').replace('\\u002f','/').replace('\\u003A',':').replace('\\u003a',':')
def discover(s): return {m.group(1).upper():m.group(0) for m in CERT_RE.finditer(normalize_html(s))}
def discover_badges(s):
    class Parser(HTMLParser):
        def __init__(self):super().__init__();self.cid=None;self.badges={}
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=='a':
                m=CERT_RE.fullmatch(a.get('href') or '')
                self.cid=m.group(1).upper() if m else None
            elif tag=='img' and self.cid:
                src=a.get('src') or '';u=urlparse(src)
                if u.scheme=='https' and u.hostname in {'assets.dio.me','hermes.dio.me','hermes.digitalinnovation.one'} and '/certificates/' not in u.path:
                    self.badges[self.cid]=src
        def handle_endtag(self,tag):
            if tag=='a':self.cid=None
    parser=Parser();parser.feed(s);return parser.badges
def extract(text):
    text=' '.join(text.split()); norm=fold(text)
    if not re.search(r'mauricio\s+dos\s+santos\b',norm): return None
    m=re.search(r'\bconcluiu\s+(?:com\s+sucesso\s+)?(?:o|a)\s+(bootcamp|curso|formação|formacao|programa|trilha|treinamento)\s*[:\-]?\s+(.+?)\s+(?:com\s+(?:uma\s+)?carga\s+hor[áa]ria|com\s+dura[çc][ãa]o|totalizando\s+|de\s+\d+\s+horas)',text,re.I)
    if not m:return {'owner':True,'title':None}
    title=m.group(2).strip(' .:–—-'); kind=fold(m.group(1));
    if not (2<=len(title)<=250) or re.search(r'https?://|certificamos que',title,re.I):return {'owner':True,'title':None}
    return {'owner':True,'title':title,'kind':'bootcamp' if kind=='bootcamp' else kind}
def get(url,limit):
    with urlopen(Request(url,headers={'User-Agent':'Hyouem-portfolio-sync/1.0 (public credentials)'}),timeout=18) as r:
        final=urlparse(r.geturl()); initial=urlparse(url)
        if final.scheme!='https' or final.hostname not in ({'www.dio.me','dio.me'} if initial.hostname in {'www.dio.me','dio.me'} else {'hermes.dio.me','hermes.digitalinnovation.one'}):raise ValueError('redirect fora da fonte autorizada')
        b=r.read(limit+1)
        if len(b)>limit:raise ValueError('resposta muito grande')
        return b

def check(cid,url):
    if not CERT_RE.fullmatch(url) or CERT_RE.fullmatch(url).group(1).upper()!=cid:return None
    try:
        data=get(url,12_000_000)
        if not data.startswith(b'%PDF-'):return None
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'cert.pdf';p.write_bytes(data)
            result=subprocess.run(['pdftotext','-f','1','-l','1','-layout',str(p),'-'],capture_output=True,timeout=20,check=True)
        return extract(result.stdout.decode('utf-8','replace'))
    except Exception as e:
        print(f'DIO {cid}: {type(e).__name__}',flush=True);return None

def main():
    file=ROOT/'data/certificates.json'; obj=json.loads(file.read_text(encoding='utf-8-sig')); rows=obj['certificates']; existing={str(c['id']).upper():c for c in rows}; links={};badges={};profile_status='indisponivel'
    try:
        page=get(PROFILE,8_000_000).decode('utf8','replace');links.update(discover(page));badges.update(discover_badges(page))
        profile_status='links encontrados' if links else 'nenhum link no HTML publico'
    except Exception as e:print('Perfil DIO:',type(e).__name__)
    # Optional browser-rendered public HTML is temporary, never committed.
    rendered=os.environ.get('DIO_PROFILE_HTML')
    if rendered and Path(rendered).is_file():
        page=Path(rendered).read_text(encoding='utf8');links.update(discover(page));badges.update(discover_badges(page))
        if links:profile_status='links encontrados'
    inbox=ROOT/'data/dio-links.json'
    if inbox.exists():
        for url in json.loads(inbox.read_text(encoding='utf8')):
            m=CERT_RE.fullmatch(url)
            if m:links[m.group(1).upper()]=url
    # Retry only unconfirmed titles and newly discovered IDs; known confirmed records preserved.
    todo={cid:c['url'] for cid,c in existing.items() if fold(str(c.get('title') or '').strip()) in GENERIC}
    todo.update({cid:url for cid,url in links.items() if cid not in existing})
    recovered=added=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(check,cid,url):(cid,url) for cid,url in todo.items()}
        for f in concurrent.futures.as_completed(futures):
            cid,url=futures[f]; result=f.result()
            if not result or not result.get('owner'):continue
            if cid not in existing:
                existing[cid]={'id':cid,'issuer':'DIO','url':url,'title':None,'image':badges.get(cid),'kind':'credencial'};added+=1
            if not existing[cid].get('image') and cid in badges:existing[cid]['image']=badges[cid]
            if result.get('title'):
                existing[cid]['title']=result['title'];existing[cid]['kind']=result['kind'];recovered+=1
    out={'certificates':list(existing.values())};
    if out!=obj:
        tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8');os.replace(tmp,file)
    missing=sum(fold(str(c.get('title') or '').strip()) in GENERIC for c in existing.values())
    msg=f'DIO: perfil {profile_status}; {len(existing)} credenciais preservadas; {added} novas; {recovered} titulos recuperados; {missing} sem titulo confirmado.'
    print(msg)
    if profile_status!='links encontrados': print('::warning::DIO nao expoe links de certificados nesta consulta. Descoberta automatica nao confirmada.')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf8') as f:f.write(msg+'\n')
if __name__=='__main__':main()
