"""CHIP NHSA pilot: verifiable official article registry; no fabricated summaries."""
import datetime,html,json,pathlib,re,urllib.request
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent
class Text(HTMLParser):
 def __init__(self):super().__init__();self.buf=[];self.in_script=False
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'):self.in_script=True
 def handle_endtag(self,tag):
  if tag in ('script','style'):self.in_script=False
 def handle_data(self,data):
  if not self.in_script:self.buf.append(data)
def main():
 sources=json.loads((ROOT/'config/sources.json').read_text(encoding='utf-8'))
 manual=json.loads((ROOT/'data/manual_links.json').read_text(encoding='utf-8'))
 now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
 entries=[];statuses=[];seen=set()
 for source in sources:
  if not source.get('enabled'):continue
  ok=0;errors=[]
  for record in source.get('articles',[]):
   url=record['url']
   if url in seen:continue
   try:
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 CHIPDaily/1.0'})
    with urllib.request.urlopen(req,timeout=20) as resp:
     body=resp.read(1000000).decode(resp.headers.get_content_charset() or 'utf-8',errors='replace')
    parser=Text();parser.feed(body);plain=re.sub(r'\s+',' ',html.unescape(' '.join(parser.buf)))
    title=record['title']
    # A page that returns HTML but not the article text is not verified.
    tokens=[x for x in re.split(r'[《》、，：（）\s]+',title) if len(x)>=5]
    if not any(x in plain for x in tokens):raise ValueError('Article title not found in returned page')
    seen.add(url);ok+=1
    entries.append({'agency':'NHSA','source':source['name'],'title':title,'url':url,'published_date':record['published_date'],'verified':True,'verification_scope':'官方文章链接可访问且正文包含标题关键词；未验证全部政策条款','analysis':'待阅读全文后形成政策解读','score':0})
   except Exception as e:errors.append(url+' : '+str(e)[:100])
  statuses.append({'name':source['name'],'status':'ok' if ok else 'failed','candidates':ok,'errors':errors})
 for record in manual:
  if all(record.get(k) for k in ('title','url','agency')) and record['url'] not in seen:
   entries.append({'agency':record['agency'],'source':'人工提交（未核实）','title':record['title'],'url':record['url'],'published_date':record.get('published_date'),'verified':False,'analysis':'待核实','score':0})
 entries.sort(key=lambda x:x.get('published_date') or '',reverse=True)
 out={'updated_at':now.isoformat(timespec='minutes'),'status':'国家医保局两栏目试运行：官方文章清单校验（不是自动发现全部新增政策）','sources':statuses,'candidates':entries}
 (ROOT/'data/latest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Official article checks:',len(entries),'statuses:',statuses)
if __name__=='__main__':main()
