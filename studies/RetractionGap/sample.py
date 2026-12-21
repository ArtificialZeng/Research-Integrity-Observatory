"""Build a fixed subset. The lag is a property of feed exports and bibliographic dates."""
from pathlib import Path
import csv,datetime as dt,hashlib,collections,os,sys,re,json
base=Path(__file__).resolve().parent
os.chdir(base)
def read(p):
 with open(p,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def doi(s):return str(s).strip().lower()
def day(s):
 m,d,y=map(int,s.split()[0].split('/'));return str(dt.date(y,m,d))
def save(name,items):
 with open(name,'w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n');w.writeheader();w.writerows(items)
def cohort(early,late):
 seen={doi(r['OriginalPaperDOI'])for r in early};pm={r['OriginalPaperPubMedID']for r in early};ids={r['Record ID']for r in early}
 a=collections.Counter(doi(r['OriginalPaperDOI'])for r in late);b=collections.Counter(doi(r['RetractionDOI'])for r in late)
 c=collections.Counter(r['OriginalPaperPubMedID']for r in late);f=collections.Counter(r['RetractionPubMedID']for r in late)
 z=[]
 for r in late:
  d,n=(doi(r[k])for k in ['OriginalPaperDOI','RetractionDOI'])
  m,p=r['OriginalPaperPubMedID'],r['RetractionPubMedID']
  date=day(r['RetractionDate'])
  if not('2025-01-01'<=date<='2025-06-30'and r['RetractionNature']=='Retraction'):continue
  if (d in seen or r['Record ID'] in ids or m in pm or a[d]!=1 or b[n]!=1 or c[m]!=1 or f[p]!=1 or d==n or m==p):continue
  if not all(re.fullmatch(r'10\.\d{4,9}/\S+',k)for k in [n,d]):continue
  if 'Unknown'in r['Reason']or'Update'in r['Reason']or not all(re.fullmatch('[1-9][0-9]{6,7}',k)for k in [m,p]):continue
  z.append(dict(rid=r['Record ID'],original=m,notice=p,date=date,orig_doi=d,notice_doi=n))
 return sorted(z,key=lambda r:(r['date'],r['original']))
if __name__=='__main__':
 for d,s,h in json.load(open('checkpoints.json')):
  if d in ['2025-12-31','2026-12-18']:assert hashlib.sha256(Path('frozen.csv'if d=='2026-12-18'else d+'.csv').read_bytes()).hexdigest()==h
 z=cohort(read('2025-12-31.csv'),read('frozen.csv'))
 save('candidates.csv',z)
 print(len(z))
