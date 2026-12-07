"""CHIP NHSA discovery experiment: RSS search plus official-URL checks.
No article is marked verified unless its official URL is fetched and matched.
"""
import datetime,html,json,pathlib,re,urllib.parse,urllib.request,xml.etree.ElementTree as ET
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
TZ=datetime.timezone(datetime.timedelta(hours=8))
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; CHIPDaily/0.2)'}
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'):self.skip+=1
 def handle_endtag(self,tag):
  if tag in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,text):
  if not self.skip:self.parts.append(text)
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=18) as r:
  return r.read(1200000).decode(r.headers.get_content_charset() or 'utf-8',errors='replace')
def official(url):
 p=urllib.parse.urlparse(url)
 return p.scheme=='https' and p.hostname in ('www.nhsa.gov.cn','nhsa.gov.cn') and p.path.startswith('/art/')
def verify(title,url):
 raw=get(url);p=Plain();p.feed(raw);text=re.sub(r'\s+',' ',html.unescape(' '.join(p.parts)))
 tokens=[x for x in re.split(r'[《》、，：（）\s]+',title) if len(x)>=6]
 return bool(tokens and any(t in text for t in tokens))
def main():
 sources=json.loads((ROOT/'config/sources.json').read_text(encoding='utf-8'))
 manual=json.loads((ROOT/'data/manual_links.json').read_text(encoding='utf-8'))
 found=[];statuses=[];seen=set()
 for source in sources:
  if not source.get('enabled'):continue
  errors=[];discovered=0;checked=0
  # Search feed is a discovery aid, not an authoritative policy source.
  query='site:nhsa.gov.cn/art/ '+source.get('query','国家医保局 医保 政策')
  feed='https://www.bing.com/search?format=rss&q='+urllib.parse.quote(query)
  try:
   xml=get(feed);root=ET.fromstring(xml)
   records=[{'title':(n.findtext('title') or '').strip(),'url':(n.findtext('link') or '').strip(),'published_date':None,'discovery':'search feed'} for n in root.findall('.//item')]
  except Exception as e:
   errors.append('搜索订阅不可用：'+str(e)[:130]);records=[]
  # Existing known articles remain useful as a separately labelled baseline.
  records.extend([dict(x,discovery='已知基准文章') for x in source.get('articles',[])])
  for x in records[:30]:
   title=x.get('title','').strip();url=x.get('url','').strip()
   if not official(url) or url in seen or not title:continue
   seen.add(url);discovered+=1
   try:
    if not verify(title,url):raise ValueError('正文未匹配到标题关键词')
    checked+=1;status='official_page_checked'
   except Exception as e:
    status='unverified';errors.append('原文核验失败：'+str(e)[:110])
   found.append({'agency':'NHSA','source':source['name'],'title':title,'url':url,'published_date':x.get('published_date'),'verified':status=='official_page_checked','verification_scope':'仅核验官网页面与标题关键词，未核实政策全部条款' if status=='official_page_checked' else '未核验','discovery':x['discovery'],'analysis':'待阅读全文后解读','score':0})
  statuses.append({'name':source['name'],'status':'ok' if checked else 'partial' if discovered else 'failed','candidates':discovered,'official_checked':checked,'errors':errors[:5]})
 for x in manual:
  if all(x.get(k) for k in ('title','url','agency')) and x['url'] not in seen:
   found.append({'agency':x['agency'],'source':'人工提交','title':x['title'],'url':x['url'],'published_date':x.get('published_date'),'verified':False,'verification_scope':'未核验','discovery':'人工','analysis':'待核实','score':0})
 out={'updated_at':datetime.datetime.now(TZ).isoformat(timespec='minutes'),'status':'NHSA自动发现实验版：搜索订阅发现 + 官网原文核验；非完整政策监测','sources':statuses,'candidates':found[:60]}
 (ROOT/'data/latest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Candidates:',len(found),'Source status:',statuses)
if __name__=='__main__':main()
