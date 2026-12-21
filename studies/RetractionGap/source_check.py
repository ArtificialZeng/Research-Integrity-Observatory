"""Optional public API check. Use --all for 327 pairs, 327 citation queries and 194 JATS reference checks.
Use --stored inside the original collection directory to check the local metadata cache instead."""
from case_test import *
from epmc import metadata,ref
from open_dates import parse
import requests,time
def related(a,k,tag):
 return any(t.get('type')==tag and t.get('source')=='MED' and t.get('id')==k for t in a.get('commentCorrectionList',{}).get('commentCorrection',[]))
def run():
 stored='--stored' in sys.argv
 ks=index('checked327') if '--all' in sys.argv else {'22134754':index('checked327')['22134754']}
 z=index('pool');edges=read('all_edges.csv');q=index('all_queries')
 if stored:
  m={v['id']:v for stem in ('meta','notice')for p in Path('cache').glob(stem+'*.json')for v in json.load(p.open())['resultList']['result']}
 elif '--all' in sys.argv:
  from notice_meta import full
  m=full()
 else:m=metadata([z[k][name]for k in ks for name in ['original','notice']])
 if '--all' in sys.argv:
  v=index('notices')
  for k,r in z.items():
   n=v[k];s=m[r['notice']]
   assert n['notice']==s['id'] and n['notice_doi']==doi(s.get('doi','')) and related(s,k,'Retraction of')
   assert n['indexed']==s['firstIndexDate']and n['published']==s['firstPublicationDate']and n['online']==s.get('electronicPublicationDate','')
   assert int(n['tag'])==int('Retraction of Publication'in s.get('pubTypeList',{}).get('pubType',[]))
  print('All notice rows checked',len(v))
 checked=references=0
 for k,n in ks.items():
  r=z[k];o=m[k];s=m[r['notice']]
  assert doi(o['doi'])==r['orig_doi'] and doi(s['doi'])==r['notice_doi']
  assert related(s,k,'Retraction of') and related(o,r['notice'],'Retraction in'),k
  assert (n['first_indexed'],n['first_published'],n['online'])==(s.get('firstIndexDate',''),s.get('firstPublicationDate',''),s.get('electronicPublicationDate','')),k
  if k not in q:continue
  p=Path('cache','cit'+k+'.json')
  if stored:assert hashlib.sha256(p.read_bytes()).hexdigest()==q[k]['sha256']
  response=ref(r);assert response and response['hitCount']==int(q[k]['n']),k
  hits={a['id']:a for a in response['resultList']['result']}
  rows=[t for t in edges if t['original']==k]
  assert set(hits)=={t['citing']for t in rows};checked+=1
  for e in rows:
   h=hits[e['citing']]
   assert e['published']==h.get('firstPublicationDate','') and e['indexed']==h.get('firstIndexDate','')
   assert e['pmcid']==h.get('pmcid','') and e['citing_doi']==doi(h.get('doi','')) and e['oa']==h.get('isOpenAccess','')
   assert int(e['flag'])==bool(re.search('retract|erratum|correction|comment|concern|withdrawn|editorial',h.get('pubType','')+' '+h.get('title','')[:40],re.I))
   if not e['sha256']:continue
   if stored:
    x=json.load(open('article_dates/'+k+'_'+e['pmcid']+'.json'))
    assert x['sha256']==e['sha256']
   else:
    time.sleep(1)
    a=requests.get('https://www.ebi.ac.uk/europepmc/webservices/rest/'+e['pmcid']+'/fullTextXML',timeout=(12,35))
    a.raise_for_status()
    x=parse(a.content,r,h)
    if x['sha256']!=e['sha256']:print('Updated XML bytes',e['pmcid'])
   assert all(str(x[t])==e[t]for t in ['citing','pmcid','pmid_ok','doi_ok','article_type','received','accepted','online'])
   assert len(x['matches'])==int(e['ref_hits'])
   if x['matches']:assert list(map(str,x['matches'][0]))==[e[t]for t in ['bib_id','doi_in_ref','pmid_in_ref','warning_in_ref']]
   references+=1
 print('Matched pairs, queries and reference checks',len(ks),checked,references)
if __name__=='__main__':run()
