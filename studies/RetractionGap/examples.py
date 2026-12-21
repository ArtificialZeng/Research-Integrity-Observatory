"""Fixed January–February audit of the late-entry subgroup, not an incidence estimate."""
from open_dates import *
import glob
def extract(stop='2025-03-01',prefix='case'):
 rows=[];queries=[]
 x={};meta=indexed()
 for r,t,s in get_targets():
  if r['date']>=stop:continue
  f=out/(r['original']+'_'+t['pmcid']+'.json')
  assert f.exists(),f
  item=json.loads(f.read_text())
  assert item['original']==r['original'] and t['id']==item['citing']
  x[(r['original'],t['id'])]=item
 for r in read('candidates.csv'):
  if r['date']>=stop:continue
  k=r['original'];f=Path('cache','cit'+k+'.json');j=json.loads(f.read_text());hits=j['resultList']['result']
  assert j['request']['queryString']=='CITES:'+k+'_MED AND FIRST_PDATE:['+r['date']+' TO 2025-12-31] AND SRC:MED'
  assert j['hitCount']==len(hits)
  queries.append(dict(original=k,n=len(hits),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
  for t in hits:
   assert t['source']=='MED'
   v=x.get((k,t['id']),{});match=v.get('matches',[])
   warning=bool(re.search('retract|erratum|correction|comment|concern|withdrawn|editorial',t.get('pubType','')+' '+t.get('title','')[:40],re.I))
   info=dict(original=k,citing=t['id'],citing_doi=doi(t.get('doi','')),published=t.get('firstPublicationDate',''),indexed=t.get('firstIndexDate',''),oa=t.get('isOpenAccess',''),pmcid=t.get('pmcid',''),flag=int(warning))
   for field in ['pmid_ok','doi_ok','received','accepted','online','article_type','sha256']:info[field]=v.get(field,'')
   info['ref_hits']=len(match)
   info['bib_id'],info['doi_in_ref'],info['pmid_in_ref'],info['warning_in_ref']=match[0]if match else ('',0,0,0)
   rows.append(info)
 save(prefix+'_queries.csv',queries);save(prefix+'_edges.csv',rows)
 print(len(queries),len(rows),len(x))
if __name__=='__main__':extract()
