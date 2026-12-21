from case_test import *
from statistics import median
def intervals():
 z=index('pool');m=index('notices');a=index('pool_dates')
 assert len(m)==len(z)==len(a)
 values=[]
 for k,r in z.items():
  t=a[k];n=m[k];b=n['indexed']if r['notice_doi']==n['notice_doi']and n['link_ok']=='1' else ''
  values.append(dict(**r,first=t['first_any'],prior=t['prior'],strict=t['first_strict'],withdrawn=t['interruptions_any'],indexed=b,lag=days(t['first_any'],r['date']),gap=days(t['first_any'],b)if b else ''))
 assert sum(r['gap']!=''for r in values)==1484
 assert sum(r['gap']!=''and r['gap']>=180 for r in values)==365
 save('board.csv',sorted(values,key=lambda r:-r['lag']))
 save('story_cases.csv',[dict(original=e['original'],notice=z[e['original']]['notice'],notice_date=z[e['original']]['date'],indexed=m[e['original']]['indexed'],citing=e['citing'],received=e['received'],accepted=e['accepted'],online=e['online'],first=a[e['original']]['first_any'],pmc=e['pmcid'],ref=e['bib_id'],warning=e['warning_in_ref'])for e in pilot(True)[1]])
def comparison():
 prior={s['Record ID']for s in read('2025-12-31.csv')if s['RetractionNature']=='Retraction'}
 groups=collections.defaultdict(list)
 for t in read('frozen.csv'):
  if t['RetractionNature']!='Retraction':continue
  try:r=day(t['RetractionDate']);o=day(t['OriginalPaperDate'])
  except (ValueError,IndexError):continue
  if '2023-01-01'<=r<='2025-12-16' and o<=r:
   groups[t['Record ID'] in prior].append(days(r,o))
 print('previously recorded',len(groups[True]),median(groups[True]),'new',len(groups[False]),median(groups[False]))
if __name__=='__main__':intervals();comparison()
