"""Read only open-access Europe PMC JATS documents for dates and bibliography identifiers. Keep no article text."""
from sample import *
import time,requests
from defusedxml import ElementTree as ET
out=base/'article_dates';out.mkdir(exist_ok=True)
def indexed():
 return {a['id']:a for f in Path('cache').glob('meta*.json') for a in json.load(f.open())['resultList']['result']}
def get_targets():
 meta=indexed()
 for r in read('candidates.csv'):
  f=base/'cache'/('cit'+r['original']+'.json')
  if not f.exists():continue
  n=meta[r['notice']]
  start=max(r['date'],n.get('firstPublicationDate',''),n.get('electronicPublicationDate',''),n['firstIndexDate'])
  for t in json.load(f.open())['resultList']['result']:
   k=t.get('pmcid','')
   if not re.fullmatch(r'PMC[0-9]+',k) or t.get('isOpenAccess')!='Y' or not t.get('doi'):continue
   if t['id']in (r['original'],r['notice']) or t.get('firstPublicationDate','')<=start or t.get('firstIndexDate','z')>'2025-12-31' or re.search('retract|erratum|correction|comment|concern|withdrawn|editorial',t.get('pubType','')+' '+t.get('title','')[:40],re.I):continue
   yield r,t,start
def parse(b,r,t):
 top=ET.fromstring(b)
 # First article only. Ignore any editorial material attached as sub-articles.
 for e in top.iter():e.tag=e.tag.split('}')[-1]
 am=top.find('./front/article-meta')
 if am is None:raise ValueError('No JATS metadata')
 ids={x.get('pub-id-type'):x.text or ''for x in am.findall('./article-id')}
 def ymd(e):
  try:return dt.date(*[int(e.findtext(tag))for tag in ('year','month','day')]).isoformat()
  except (ValueError,TypeError):return ''
 dates={v.get('date-type'):ymd(v)for v in am.findall('./history/date')}
 online=sorted(v for v in [ymd(d)for d in am.findall('./pub-date')if d.get('pub-type')=='epub'or d.get('publication-format')=='electronic']if v)
 refs=[]
 for item in top.findall('./back//ref'):
  pm=set((x.text or '').strip()for x in item.findall('.//pub-id') if x.get('pub-id-type')=='pmid')
  ds=set(doi(x.text or '')for x in item.findall('.//pub-id')if x.get('pub-id-type')=='doi')
  if r['orig_doi']in ds or r['original']in pm:
   refs.append((item.get('id',''),int(r['orig_doi']in ds),int(r['original']in pm),int(bool(re.search(r'retract|withdrawn|撤稿',' '.join(item.itertext()),re.I)))))
 return dict(original=r['original'],citing=t['id'],pmcid=t['pmcid'],article_type=top.get('article-type',''),pmid_ok=ids.get('pmid','')==t['id'],doi_ok=doi(ids.get('doi',''))==doi(t['doi']),received=dates.get('received',''),accepted=dates.get('accepted',''),online=online[0]if online else '',matches=refs,sha256=hashlib.sha256(b).hexdigest())
def main():
 s=requests.Session();s.headers.update({'User-Agent':'Publication-date-audit/1.0 (OA bibliographic metadata)'})
 for r,t,start in get_targets():
  k=t['pmcid'];dest=out/(r['original']+'_'+k+'.json')
  if dest.exists():continue
  try:
   url='https://www.ebi.ac.uk/europepmc/webservices/rest/'+k+'/fullTextXML'
   a=s.get(url,timeout=(12,30))
   if a.status_code==429:time.sleep(50);continue
   a.raise_for_status()
   x=parse(a.content,r,t);dest.write_text(json.dumps(x))
   print(k,x['received'],start,len(x['matches']),x['pmid_ok'],x['doi_ok'],flush=True)
  except Exception as e:print(k,type(e).__name__,str(e)[:90],flush=True)
  time.sleep(1)
if __name__=='__main__':main()
