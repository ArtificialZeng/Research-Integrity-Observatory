"""Check compact evidence files, including identifiers, every period of coverage and the cited examples.
Run python3 verify.py with no interpreter optimization. This script needs only the standard library.
"""
from sample import *
import statistics
from datetime import date
def days(a,b):return (date.fromisoformat(a)-date.fromisoformat(b)).days
def index(f,key='original'):
 data=read(f+'.csv');x={r[key]:r for r in data}
 assert len(x)==len(data)
 return x
def density(x):
 return dict(N=len(x),minimum=min(x),median=statistics.median(x),at_least_90=sum(d>=90 for d in x),at_least_180=sum(d>=180 for d in x),at_least_365=sum(d>=365 for d in x),maximum=max(x))
def exam():
 feed=read('feed.csv');z=index('pool');path=index('pool_dates')
 assert len(feed)==len({i['commit']for i in feed})==563 and len(z)==1485
 assert list(z)==list(path)
 assert [s['date']for s in feed]==sorted(s['date']for s in feed)
 assert all(re.fullmatch('[a-f0-9]{64}',a['sha256'])for a in feed)
 for k in ('rid','original','notice','notice_doi','orig_doi'):
  assert len({r[k]for r in z.values()})==len(z)
 counts=collections.defaultdict(list)
 for r in read('spans.csv'):
  k,t=r['original'],r['identifier'];lo=int(r['start']);hi=int(r['end'])
  assert k in z and 0<=lo<=hi<len(feed)
  seq=counts[k,t]
  if seq:assert seq[-1]+1<lo
  seq.extend(range(lo,hi+1))
 late={k for k,v in path.items()if v['first_any']>'2025-12-31'}
 assert late==set(index('candidates')) and len(late)==327
 for k,a in path.items():
  assert '2025-01-01'<=z[k]['date']<='2025-06-30'
  for t in ['any','id','doi','pmid','strict']:
   s=counts[k,t]
   assert s[-1]==len(feed)-1 and 0<s[0]<len(feed)
   assert a['first_'+t]==feed[s[0]]['date'][:10] and int(a['interruptions_'+t])==len(feed)-s[0]-len(s)
   if t=='any':assert a['prior']==feed[s[0]-1]['date'][:10]
   if k in late:assert a['first_'+t]==a['first_any']and a['interruptions_'+t]=='0'
   assert set(s)<=set(counts[k,'any'])
 digest={}
 for t in ('first_any','first_strict'):
  digest[t]=density([days(path[k][t],r['date']) for k,r in z.items()])
 assert digest['first_any']['median']==70 and digest['first_any']['at_least_365']==160
 assert digest['first_any']['at_least_180']==371
 digest['calendar_late']=len(late)
 digest['dips']=sum(x['interruptions_any']!='0'for x in path.values())
 digest['prefixes']=len({z[k]['orig_doi'].split('/')[0]for k in late})
 hits=collections.Counter(z[k]['orig_doi'].split('/')[0]for k in late)
 p,ct=hits.most_common(1)[0]
 digest['prefix_removed']=[p,len(late)-ct,sum(i['orig_doi'].split('/')[0]!=p for i in z.values())]
 c=index('checked327')
 assert c.keys()==late and all(r['doi_ok']==r['pmid_ok']=='1'for r in c.values())
 digest['late_index']=density([days(path[k]['first_any'],r['first_indexed'])for k,r in c.items()])
 digest['indexed_by_yearend']=sum(r['first_indexed']<='2025-12-31'for r in c.values())
 assert digest['indexed_by_yearend']==321
 dates={s['date'][:10]:s for s in feed}
 assert (dates['2024-12-31']['r2024'],dates['2025-12-31']['r2025'],dates['2026-12-18']['r2024'],dates['2026-12-18']['r2025'])==('3750','4306','6523','6042')
 same=[t for t in feed if t['date'][:10]>='2025-12-31']
 assert len(same)==241 and all(int(t['r2025'])<int(t['r2024'])for t in same)
 assert Path('notices.csv').exists()
 meta=index('notices')
 assert meta.keys()==z.keys()
 concordant={k for k,v in meta.items()if v['link_ok']=='1'and v['notice_doi']==z[k]['notice_doi']and v['indexed']}
 assert late<=concordant
 for k in late:
  assert c[k]['first_indexed']==meta[k]['indexed']and c[k]['first_published']==meta[k]['published']
  assert meta[k]['reverse']=='1' and meta[k]['orig_doi']==z[k]['orig_doi']
 for key,group in [('index_all',concordant),('dates_agree',{k for k in concordant if meta[k]['published']==meta[k]['online']==z[k]['date']})]:
  digest[key]=density([days(path[k]['first_any'],meta[k]['indexed'])for k in group])
  digest[key]['late']=len(late&group)
  digest[key]['feed_earlier']=sum(path[k]['first_any']<meta[k]['indexed'] for k in group)
 assert len(concordant)==1484 and digest['index_all']['at_least_180']==365 and digest['index_all']['median']==52
 assert digest['index_all']['feed_earlier']==31 and digest['index_all']['at_least_365']==124
 assert digest['dates_agree']['N']==896 and digest['dates_agree']['at_least_180']==240
 assert {k for k in z if k not in concordant}=={'30138337'}
 assert max(days(v['first_any'],v['prior'])for v in path.values())==5
 last2025=max(i for i,r in enumerate(feed)if r['date'][:10]<='2025-12-31')
 assert {k for k in z if last2025 not in counts[k,'any']}==late
 assert all(z[k]['notice']==meta[k]['notice']for k in z)
 assert sum(days(path[k]['prior'],meta[k]['indexed'])>=180 for k in concordant)==365
 if '--expanded' not in sys.argv or not Path('citations.csv').exists():return digest,[]
 queries=index('queries');links=read('citations.csv')
 assert queries.keys()==late
 assert len(links)==len({(a['original'],a['citing'])for a in links})
 raw_counts=collections.Counter(t['original']for t in links)
 assert all(raw_counts[k]==int(t['results'])for k,t in queries.items())
 def good(row):
  k=row['original'];original=z[k];n=meta[k]
  if row['citing']in (k,original['notice'])or row['title_flag']!='0' or row['verified']!='1':return False
  if re.search('retract|withdraw|erratum|correction|comment|concern|corrigendum|editorial|notice',row['types'],re.I):return False
  if not row['citing_doi'].startswith('10.') or row['citing_doi'] in (original['orig_doi'],original['notice_doi']):return False
  if not row['online'] or row['online']!=row['published']or not row['indexed']or row['indexed']>'2025-12-31':return False
  start=max(original['date'],n['indexed'],n['published'],n['online'])
  return start<row['online']<='2025-12-31'<path[k]['first_any']
 kept={(a['original'],a['citing']):a for a in links if good(a)}
 digest['citations']=[len(links),len(kept),len(set(k for k,j in kept)),len(set(j for k,j in kept))]
 digest['not_verified']=sum(a['verified']!='1'for a in links)
 def gap(k,row):
  return days(row['published'],max(z[k]['date'],meta[k]['indexed'],meta[k]['published'],meta[k]['online']))
 digest['after90']=sum(gap(k,row)>=90 for (k,j),row in kept.items())
 digest['after180']=sum(gap(k,row)>=180 for (k,j),row in kept.items())
 digest['exact_dates']=sum(meta[k]['online']==meta[k]['published']==z[k]['date']for k,j in kept)
 cases=[]
 if Path('xml_check.csv').exists():
  for x in read('xml_check.csv'):
   k=x['original'];j=x['citing']
   if (k,j)not in kept:continue
   t=kept[k,j];assert x['pmcid']==t['pmcid']
   if x['doi_ok']!=x['pmid_ok']or x['doi_ok']!='True' or x['article_type']not in ('research-article','review-article'):continue
   if x['doi_in_ref']!=x['pmid_in_ref']or x['doi_in_ref']!='1'or x['ref_count']!='1':continue
   if x['online']!=t['online']or not (meta[k]['published']==meta[k]['online']==z[k]['date']):continue
   if max(z[k]['date'],meta[k]['indexed'])<x['received']<=x['accepted']<=x['online']<path[k]['first_any']:
    cases.append([k,j,x['pmcid'],x['received'],x['accepted'],x['online'],x['reference'],x['warning_in_ref']])
 digest['examples']=len(cases)
 return digest,cases
if __name__=='__main__':
 digest,cases=exam();print(json.dumps(digest,indent=2));print('Examples',cases[:3])
 if '--expanded' not in sys.argv and Path('summary.json').exists():assert json.load(open('summary.json'))==digest
