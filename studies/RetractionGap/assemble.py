"""Turn cached responses into compact bibliographic evidence. No names, abstracts or full text are exported."""
from sample import *
import statistics as st,glob
def meta():
 idx={}
 for pattern in ['meta*.json','notice*.json','check*.json']:
  for p in (base/'cache').glob(pattern):
   j=json.load(p.open())
   assert j['hitCount']==len(j['resultList']['result'])
   for r in j['resultList']['result']:
    assert r['source']=='MED' and r['id']==r['pmid']
    idx[r['id']]=r
 return idx
def okref(a,k,tag):
 return any(t.get('type')==tag and t.get('source')=='MED' and t.get('id')==k for t in a.get('commentCorrectionList',{}).get('commentCorrection',[]))
def analyze():
 z=read('pool.csv');p={r['original']:r for r in read('pool_dates.csv')};m=meta()
 output=[];links=[];checks=[];absent=[];authors=set()
 for r in z:
  k=r['original'];n=r['notice'];o=m.get(k);s=m.get(n);f=p[k]
  if not s:absent.append(n);continue
  notice_type=int('Retraction of Publication' in s.get('pubTypeList',{}).get('pubType',[]))
  row=dict(original=k,notice=n,notice_doi=doi(s.get('doi','')),link_ok=int(okref(s,k,'Retraction of')),tag=notice_type,online=s.get('electronicPublicationDate',''),published=s.get('firstPublicationDate',''),indexed=s.get('firstIndexDate',''),reverse='',orig_doi='')
  if f['first_any']>='2026-01-01':
   assert o and okref(o,n,'Retraction in') and doi(o['doi'])==r['orig_doi']
   row.update(reverse=1,orig_doi=doi(o['doi']))
   cache=Path('cache','cit'+k+'.json')
   if cache.exists():
    j=json.load(cache.open());hits=j['resultList']['result']
    assert len(hits)==j['hitCount'] and j['request']['queryString']=='CITES:'+k+'_MED AND FIRST_PDATE:['+r['date']+' TO 2025-12-31] AND SRC:MED'
    checks.append(dict(original=k,results=len(hits),sha256=hashlib.sha256(cache.read_bytes()).hexdigest()))
    for item in hits:
     ident=item['id'];assert item['source']=='MED'
     q=m.get(ident,{})
     flags='|'.join(q.get('pubTypeList',{}).get('pubType',[]))
     title_flag=int(bool(re.match(r'\s*(?:\[|\()?\s*(retract|correction|publisher correction|author correction|erratum|withdraw|expression of concern|corrigendum|editorial|comment (?:on|to))',item.get('title',''),re.I)))
     links.append(dict(original=k,citing=ident,citing_doi=doi(item.get('doi','')),online=q.get('electronicPublicationDate',''),published=item.get('firstPublicationDate',''),indexed=item.get('firstIndexDate',''),access=item.get('isOpenAccess',''),pmcid=item.get('pmcid',''),types=flags,title_flag=title_flag,verified=int(bool(q) and doi(q.get('doi',''))==doi(item.get('doi',''))and q.get('firstPublicationDate')==item.get('firstPublicationDate')and q.get('firstIndexDate')==item.get('firstIndexDate'))))
  output.append(row)
 print('notices',len(output),'missing',len(absent),'links',len(links),'queries',len(checks),'verified',sum(r['verified']for r in links),flush=True)
 print('index',collections.Counter((r['link_ok'],r['tag'],bool(r['indexed']))for r in output))
 print('mismatch DOI',sum(r['notice_doi']!=t['notice_doi']for r,t in zip(output,z)) if len(output)==len(z)else '-')
 if absent:return
 save('notices.csv',output)
 if len(checks)!=327:return
 save('queries.csv',checks);save('citations.csv',links)
 if not all(v['verified']for v in links):return
 x=[]
 for f in sorted(Path('article_dates').glob('*.json')):
  a=json.load(open(f));match=a.pop('matches');a['ref_count']=len(match)
  a['reference']=match[0][0]if match else ''
  for i,s in enumerate(['doi_in_ref','pmid_in_ref','warning_in_ref']):a[s]=match[0][i+1] if match else 0
  x.append(a)
 save('xml_check.csv',x)
if __name__=='__main__':analyze()
