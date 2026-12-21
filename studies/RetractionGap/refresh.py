"""Independent checks against committed public releases, separate from the assistant summaries."""
import csv,collections,calendar,re
from datetime import date,timedelta
from pathlib import Path
def read(name):
 with open(name,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def poll():
 feed=read('feed.csv');days=[date.fromisoformat(r['date'][:10])for r in feed]
 pool={a['original']:a for a in read('pool.csv')}
 start={r['original']:date.fromisoformat(r['indexed'])for r in read('notices.csv')if r['link_ok']=='1'and r['notice_doi']==pool[r['original']]['notice_doi']}
 assert len(start)==1484
 visible=[set()for d in days]
 for t in read('spans.csv'):
  if t['identifier']=='any'and t['original'] in start:
   for n in range(int(t['start']),int(t['end'])+1):visible[n].add(t['original'])
 for d in read('quarter_end_snapshots.csv'):
  if d['identifier_mode']!='any':continue
  cut=date.fromisoformat(d['cutoff_date']);known={k for k,day in start.items()if day<=cut}
  j=max(j for j,u in enumerate(days)if u<=cut)
  assert int(d['indexed_denominator'])==len(known)and int(d['unmatched_total'])==len(known-visible[j])
 print('matched all quarters, any identifier')
 present=[set()for i in range(11)];count=[0]*11;seen=set()
 for t in range((days[-1]-days[0]).days+1):
  d=days[0]+timedelta(t)
  if d in days:present[0]=visible[max(j for j,t in enumerate(days)if t==d)]
  seen.update(k for k in start if start[k]<=d)
  present[d.weekday()+1]=present[0]
  if d.day==1:present[8]=present[0]
  if d.day==15:present[9]=present[0]
  if (d+timedelta(1)).day==1:present[10]=present[0]
  for j in range(11):count[j]+=len(seen-present[j])
 print('file',count[0]/len(start),'additional by week then month',[(x-count[0])/len(start)for x in count[1:]])

poll()
rows=read('feed.csv')
days={x['date'][:10]:x for x in rows}
baseline=max(t for t in days if t<'2026')
d=sorted(t for t in days if t>=baseline)
for label,expected in [('r2024',(645,89,30)),('r2025',(1736,162,40))]:
 diff=[int(days[b][label])-int(days[a][label]) for a,b in zip(d,d[1:])]
 assert min(diff)==0 and (sum(diff),sum(x>0 for x in diff),max(diff))==expected
 print(label,len(diff),expected)
