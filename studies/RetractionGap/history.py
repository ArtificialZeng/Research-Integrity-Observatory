"""Independent checks against committed public releases, separate from the assistant summaries."""
import csv,collections,calendar,re
from datetime import date,timedelta
from pathlib import Path
def read(name):
 with open(name,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def doi_checks():
 for f in ['2025-12-31','frozen']:
  x=read(''+f+'.csv');keys=collections.defaultdict(set);notices=collections.defaultdict(set);ids=collections.defaultdict(set)
  for row in x:
   a=row['OriginalPaperDOI'].lower().strip();b=row['RetractionDOI'].lower().strip()
   if re.fullmatch(r'10\.\d{4,9}/\S+',a):
    keys[a].add(row['RetractionNature']);ids[a].add(row['Record ID'])
   if re.fullmatch(r'10\.\d{4,9}/\S+',b):notices[b].add(row['Record ID'])
  out=sum(len(s)>1 for s in keys.values()),sum({'Retraction','Correction'}<=s for s in keys.values()),sum(len(ids[k]|notices[k])>1 for k in ids.keys()&notices.keys())
  print(f,out)
  assert out==((2187,628,250)if f!='frozen'else(2513,753,277))

from statistics import median
from datetime import datetime
def parse(t):return datetime.strptime(t.split(' ')[0],'%m/%d/%Y').date()
def select(path,year=None):
 for r in read(path):
  if r['RetractionNature']!='Retraction':continue
  try:d=parse(r['RetractionDate'])
  except (ValueError,IndexError):continue
  if year and (d.year!=year or (d.month,d.day)>(12,16)):continue
  yield r
def ages():
 old={r['Record ID']for r in select('2025-12-31.csv')}
 g=[[],[]];cells=collections.defaultdict(lambda:[[],[]])
 for r in select('frozen.csv'):
  try:d=parse(r['RetractionDate']);o=parse(r['OriginalPaperDate'])
  except (ValueError,IndexError):continue
  if d<date(2023,1,1)or d>date(2025,12,16) or d<o:continue
  j=int(r['Record ID'] not in old)
  g[j].append((d-o).days)
  cells[r['Journal'].strip().lower(),d.year][j].append((d-o).days)
 print('All',[(len(x),median(x)) for x in g])
 print('Shared journal-year cells',[(len(x),median(x)) for x in [[t for c in cells.values()if all(c)for t in c[j]]for j in range(2)]])
 assert list(map(median,g))==[574,1033.5]
def labels():
 for p in ['2025-12-31.csv','frozen.csv']:
  for y in (2024,2025):
   rows=list(select(p,y));n=sum('Investigation by Journal/Publisher' in {t.strip()for t in r['Reason'].split(';')} for r in rows)
   print(p,y,n,len(rows),round(n*100/len(rows),3))
doi_checks();ages();labels()
for p in ['2025-12-31.csv','frozen.csv']:
 for y in (2024,2025):
  rows=list(select(p,y))
  for remove in [False,True]:
   cells=[r for r in rows if not remove or r['Publisher'].strip()!='IOS Press (bought by Sage November 2023)']
   n=sum('Computer-Aided Content or Computer-Generated Content' in {t.strip()for t in r['Reason'].split(';')}for r in cells)
   print(p,y,'excluded' if remove else 'all',n,len(cells),round(n*100/len(cells),3))
