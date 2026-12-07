"""CHIP discovery MVP: collect candidate links, NOT verified policy summaries."""
import json,re,datetime,urllib.request,urllib.parse,pathlib,html
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
read=lambda p:json.loads((ROOT/p).read_text(encoding='utf-8'))
class Links(HTMLParser):
 def __init__(self):super().__init__();self.href=None;self.parts=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.href=dict(attrs).get('href');self.parts=[]
 def handle_data(self,data):
  if self.href is not None:self.parts.append(data)
 def handle_endtag(self,tag):
  if tag=='a' and self.href is not None:
   title=html.unescape(' '.join(self.parts)).strip();title=re.sub(r'\s+',' ',title)
   if title and self.href:self.links.append((title,self.href))
   self.href=None;self.parts=[]
def collect():
 sources=read('config/sources.json');rules=read('config/rules.json');products=read('config/products.json');items=[];statuses=[];seen=set()
 for source in sources:
  if not source['enabled']:continue
  try:
   if source['kind']!='html':raise ValueError('Unsupported automatic source type')
   req=urllib.request.Request(source['url'],headers={'User-Agent':'Mozilla/5.0 (compatible; CHIPDailyPersonalMonitor/0.1)'})
   with urllib.request.urlopen(req,timeout=18) as response:
    raw=response.read(1200000);charset=response.headers.get_content_charset() or 'utf-8'
   parser=Links();parser.feed(raw.decode(charset,errors='replace'))
   found=0
   for title,href in parser.links:
    if len(title)<9 or len(title)>160 or any(x in title for x in rules['exclude_keywords']):continue
    score=sum(4 for x in rules['keywords_high'] if x.lower() in title.lower())+sum(1 for x in rules['keywords_medium'] if x.lower() in title.lower())
    if score<=0:continue
    url=urllib.parse.urljoin(source['url'],href)
    if not url.startswith(('https://','http://')) or url in seen:continue
    seen.add(url);found+=1
    related=[p['name'] for p in products['products'] if any(k.lower() in title.lower() for k in p['keywords'])] if rules['az_analysis_enabled'] else []
    items.append({'agency':source['agency'],'source':source['name'],'title':title,'url':url,'score':score,'az_match_hint':related,'published_date':None,'verified':False,'analysis':'待阅读原文核实，不自动生成政策结论'})
   statuses.append({'name':source['name'],'status':'ok','candidates':found})
  except Exception as e:statuses.append({'name':source['name'],'status':'failed','reason':str(e)[:180]})
 for x in read('data/manual_links.json'):
  if all(x.get(k) for k in ('title','url','agency')) and x['url'] not in seen:
   items.append({'agency':x['agency'],'source':'人工提交','title':x['title'],'url':x['url'],'score':10,'az_match_hint':[],'published_date':x.get('published_date'),'verified':False,'analysis':'待阅读原文核实'});seen.add(x['url'])
 items.sort(key=lambda x:x['score'],reverse=True)
 output={'updated_at':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='minutes'),'status':'候选政策线索（非已核实简报）','sources':statuses,'candidates':items[:80]}
 (ROOT/'data/latest.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Saved',len(output['candidates']),'candidates; source statuses:',statuses)
if __name__=='__main__':collect()
