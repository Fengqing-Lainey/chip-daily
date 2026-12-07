"""CHIP NHSA official-list monitor. Standard library only; no access-control bypass."""
import datetime, html, json, pathlib, re, urllib.parse, urllib.request
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
TZ=datetime.timezone(datetime.timedelta(hours=8))
SOURCES=[('国家医保局·政策法规','https://www.nhsa.gov.cn/col/col104/index.html','104'),('国家医保局·通知公告','https://www.nhsa.gov.cn/col/col109/index.html','109')]
HEADERS={'User-Agent':'CHIPDaily/1.0 (personal noncommercial policy monitoring)','Accept':'text/html,application/xhtml+xml'}
class Anchors(HTMLParser):
 def __init__(self):super().__init__();self.current=None;self.items=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.current={'href':dict(attrs).get('href',''),'parts':[]}
 def handle_data(self,data):
  if self.current is not None:self.current['parts'].append(data)
 def handle_endtag(self,tag):
  if tag=='a' and self.current is not None:
   title=re.sub(r'\s+',' ',html.unescape(''.join(self.current['parts']))).strip()
   self.items.append((title,self.current['href']));self.current=None

def fetch(url):
 req=urllib.request.Request(url,headers=HEADERS)
 with urllib.request.urlopen(req,timeout=16) as r:
  data=r.read(1800000);charset=r.headers.get_content_charset() or 'utf-8'
 return data.decode(charset,errors='replace')

def official(url):
 p=urllib.parse.urlparse(url)
 return p.scheme=='https' and p.hostname in ('nhsa.gov.cn','www.nhsa.gov.cn') and re.fullmatch(r'/art/\d{4}/\d{1,2}/\d{1,2}/art_\d+_\d+\.html',p.path) is not None

def main():
 dest=ROOT/'data';dest.mkdir(exist_ok=True)
 oldpath=dest/'history.json'
 try:old=json.loads(oldpath.read_text(encoding='utf-8')) if oldpath.exists() else []
 except (ValueError,OSError):old=[]
 history={x['url']:x for x in old if isinstance(x,dict) and x.get('url')}
 status=[];fresh=[]
 for name,url,category in SOURCES:
  try:
   page=fetch(url);parser=Anchors();parser.feed(page);count=0
   for title,href in parser.items:
    link=urllib.parse.urljoin(url,href)
    if not official(link) or len(title)<8:continue
    # Category ID is the art_<category>_ segment; avoids mixing news with policy.
    if not re.search(r'/art_'+category+r'_\d+\.html',link):continue
    if link in history:continue
    m=re.search(r'/art/(\d{4})/(\d{1,2})/(\d{1,2})/',link)
    date=f'{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}' if m else None
    record={'agency':'NHSA','source':name,'title':title,'url':link,'published_date':date,'first_seen':datetime.datetime.now(TZ).date().isoformat(),'verified':False,'verification_scope':'官网栏目链接发现，尚未核验正文','analysis':'待核实原文后解读','score':0,'discovery':'官方栏目列表'}
    history[link]=record;fresh.append(record);count+=1
   status.append({'name':name,'status':'ok','new':count,'links_found':sum(1 for t,h in parser.items if official(urllib.parse.urljoin(url,h))),'error':None})
  except Exception as e:
   status.append({'name':name,'status':'failed','new':0,'error':str(e)[:200]})
 # Preserve history on failure. Never convert failure into 'no new policy'.
 records=sorted(history.values(),key=lambda x:(x.get('published_date') or '',x.get('first_seen') or ''),reverse=True)[:400]
 oldpath.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 result={'updated_at':datetime.datetime.now(TZ).isoformat(timespec='minutes'),'status':'NHSA官方栏目自动发现；仅发现链接，正文尚待核实','sources':status,'new_count':len(fresh),'new_items':fresh,'candidates':records[:60]}
 (dest/'latest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('New',len(fresh),'source status',status)
if __name__=='__main__':main()
