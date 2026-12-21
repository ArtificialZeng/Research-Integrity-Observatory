"""Recompute the receipt-date test from published bibliographic identifiers and JATS metadata."""
from verify import *
def pilot(full=False):
 prefix='all' if full else 'case'
 q=index(prefix+'_queries');late=index('checked327');pool=index('pool');p=index('pool_dates')
 edges=read(prefix+'_edges.csv');assert len(edges)==len({(t['original'],t['citing'])for t in edges})
 assert set(q)=={k for k,r in late.items()if full or r['date']<'2025-03-01'} and len(q)==(327 if full else 82)
 counts=collections.Counter(t['original']for t in edges)
 for k,y in q.items():assert int(y['n'])==counts[k]
 xml=[];examples=[];prior=[];warnings=[]
 for row in edges:
  k=row['original'];r=late[k];a=pool[k]
  public=max(r['date'],r['first_indexed'],r['first_published'],r['online'])
  ok=(re.fullmatch(r'PMC[0-9]+',row['pmcid']) and row['oa']=='Y' and row['citing_doi'] and row['citing']not in [k,r['notice']] and row['published']>public and row['indexed'] and row['indexed']<='2025-12-31' and row['flag']=='0')
  assert bool(ok)==bool(row['sha256']),row
  if not ok:continue
  xml.append(row)
  if row['pmid_ok']!='True' or row['doi_ok']!='True' or row['article_type']not in ['research-article','review-article']:continue
  if row['ref_hits']!='1' or row['doi_in_ref']!='1'or row['pmid_in_ref']!='1':continue
  if not r['date']==r['first_published']==r['online'] or row['online']!=row['published']:continue
  if not(row['received'] and row['received']<=row['accepted']<=row['online']<p[k]['first_any']):continue
  if row['received']<=public:prior.append(row);continue
  examples.append(row)
  if row['warning_in_ref']=='1':warnings.append(row)
 results=dict(queried=len(q),edges=len(edges),open_xml=len(xml),examples=len(examples),distinct_originals=len({r['original']for r in examples}),distinct_citing=len({r['citing']for r in examples}),warning=len(warnings),prior=len(prior))
 if full:
  part=pilot()
  assert set((r['original'],r['citing']) for r in part[1])<=set((r['original'],r['citing']) for r in examples)
  assert len(edges)==463 and len(xml)==194 and len({r['pmcid']for r in xml})==193
  assert len({r['citing']for r in edges})==460
  assert all(k['published']<= '2025-12-31'and k['published']>=late[k['original']]['date']for k in edges)
  assert (len(examples),len(prior),len(warnings),results['distinct_originals'],results['distinct_citing'])==(25,28,2,23,24)
  assert all(r['received']<r['accepted']<r['online']for r in examples)
  assert len({(r['pmcid'],r['bib_id'])for r in examples})==25
  countdown=[days(r['received'],max(late[r['original']]['date'],late[r['original']]['first_indexed']))for r in examples]
  ahead=[days(p[r['original']]['first_any'],r['online'])for r in examples]
  assert [sum(g>=d for g in countdown)for d in (30,90,180)]==[17,5,2]
  assert [sum(g>=d for g in ahead)for d in (30,90,180)]==[25,21,15]
  assert len({r['citing_doi']for r in examples})==24
  assert all(r['indexed']<='2025-12-31'and r['online']==r['published'] for r in examples)
  alt=next(r for r in edges if r['citing']=='40584756'and r['original']=='37379942')
  assert alt['published']=='2025-06-27'and alt['online']=='2025-06-23'and alt not in examples
  assert all(r['published']>='2025-01-01' for r in examples)
 return results,examples,prior
if __name__=='__main__':
 result,examples,earlier=pilot()
 print('January and February',result)
 if Path('all_edges.csv').exists():
  result,examples,earlier=pilot(True);print('January through June',result)
  if Path('citations.csv').exists():
   sys.argv.append('--expanded')
   a,alt=exam()
   assert a['citations']==[463,315,165,314] and a['not_verified']==0
   assert {(v[0],v[1])for v in alt}=={(r['original'],r['citing']) for r in examples}
   print('Verified independent metadata filter and XML timeline agreement')
 for row in examples:print(row['original'],row['citing'],row['pmcid'],row['received'],row['online'],row['warning_in_ref'])
