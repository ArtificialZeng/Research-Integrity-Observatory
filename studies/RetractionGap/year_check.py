"""End-of-day file membership relative to the Europe PMC indexing date. Run from this folder with Python 3.10+."""
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict,Counter
import csv,statistics as st,calendar,bisect
if not __debug__:raise SystemExit("Run with assertions enabled.")
def rows(f):
 with open(f,newline='',encoding='utf-8-sig')as fp:return list(csv.DictReader(fp))
a=''
f=rows(a+'feed.csv')
days=[date.fromisoformat(t['date'][:10])for t in f]
assert days==sorted(days)
pool={x['original']:x for x in rows(a+'pool.csv')}
S={r['original']:date.fromisoformat(r['indexed'])for r in rows(a+'notices.csv')if r['link_ok']=='1'and pool[r['original']]['notice_doi']==r['notice_doi']}
spans=defaultdict(list)
for r in rows(a+'spans.csv'):
 if r['identifier']=='any':spans[r['original']].append((int(r['start']),int(r['end'])))
valid={k:d for k,d in S.items()if days[0]<=d<=days[-1]-timedelta(days=365)}
def present(k,horizon):
 ix=bisect.bisect_right(days,valid[k]+timedelta(days=horizon))-1
 return any(lo<=ix<=hi for lo,hi in spans[k])
res=[sum(present(k,d)for k in valid)for d in (30,60,90,180,365)]
print('Matched, eligible, present at 30/60/90/180/365 days',len(S),len(valid),res)
assert res==[551,766,956,1118,1355]and len(valid)==1477
