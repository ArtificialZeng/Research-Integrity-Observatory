"""Independent standard-library scan of the archived public Git history.
Usage: python3 replica.py path/to/retraction-watch-data.git
Use the bare repository obtained with git clone --bare; no checkout is needed.
"""
from pathlib import Path
import csv,io,subprocess,sys,datetime,hashlib,os,collections,re
os.chdir(Path(__file__).resolve().parent)
git=['git','--git-dir='+sys.argv[1]]
def read(name):
 with open(name,newline='',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
expected=read('feed.csv')
cohort=read('pool.csv')
doi={r['orig_doi']:r['original'] for r in cohort}
pm={r['original'] for r in cohort}
tip='1dbe1d041cfe4962a22b2e1a0c3bb8188bd40107'
logs=subprocess.check_output(git+['rev-list','--reverse','--first-parent',tip]).decode().splitlines()
tree=subprocess.run(git+['cat-file','--batch-check=%(objectname)'],input=''.join(x+':retraction_watch.csv\n'for x in logs).encode(),capture_output=True,check=True).stdout.splitlines()
delta=[(c,q.decode())for i,(c,q)in enumerate(zip(logs,tree))if b'missing'not in q and (not i or q!=tree[i-1])]
assert [x[0] for x in delta]==[s['commit'] for s in expected],(len(delta),len(expected))
out=Path('verification');out.mkdir(exist_ok=True)
def clean(x):
 return x.strip().lower().removeprefix('https://doi.org/').removeprefix('http://doi.org/').removeprefix('http://dx.doi.org/').removeprefix('https://dx.doi.org/').removeprefix('doi:').strip()
proc=subprocess.Popen(git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for i,((sha,obj),ex)in enumerate(zip(delta,expected)):
 dest=out/(sha+'.csv')
 if dest.exists():continue
 proc.stdin.write((obj+'\n').encode());proc.stdin.flush()
 header=proc.stdout.readline().split();raw=proc.stdout.read(int(header[2]))
 assert proc.stdout.read(1)==b'\n' and hashlib.sha256(raw).hexdigest()==ex['sha256']
 data=csv.reader(io.TextIOWrapper(io.BytesIO(raw),encoding='utf-8-sig',newline='',errors='surrogateescape'))
 h=next(data);assert h[14:17]==['OriginalPaperDOI','OriginalPaperPubMedID','RetractionNature'],h
 hits=set();times=collections.Counter();all_rt=0;n=0
 for r in data:
  if not r:continue
  n+=1
  if r[16]!='Retraction':continue
  all_rt+=1;times[r[10].split(' ',1)[0].split('/')[-1]]+=1
  rawdoi=r[14].strip().lower();code=r[15].strip()
  if not rawdoi.isascii() or not code.isascii():assert not any(0xdc80<=ord(c)<=0xdcff for c in rawdoi+code)
  if rawdoi in doi or code in pm or rawdoi.startswith(('http','doi:')):
   orig=doi.get(clean(rawdoi))
   if orig or code in pm:hits.add((orig or '',code if code in pm else ''))
 assert n==int(ex['rows']) and all_rt==int(ex['total'])and all(times[y]==int(ex['r'+y])for y in ['2023','2024','2025','2026']),ex
 with dest.with_suffix('.tmp').open('w',newline='')as f:csv.writer(f).writerows(sorted(hits))
 dest.with_suffix('.tmp').replace(dest)
 if i%40==0:print(i,ex['date'],len(hits),flush=True)
proc.stdin.close();assert proc.wait()==0
seen=collections.defaultdict(list);loose=collections.defaultdict(list)
for j,(sha,obj)in enumerate(delta):
 with open(out/(sha+'.csv'),newline='')as f:
  for a,b in csv.reader(f):
   if a==b:seen[a].append(j)
   for k in {a,b}-{''}:loose[k].append(j)
for row in read('pool_dates.csv'):
 k=row['original'];start=seen[k][0]
 assert expected[start]['date'][:10]==row['first_strict'],(k,expected[start]['date'],row)
 assert len(expected)-start-len(seen[k])==int(row['interruptions_strict'])
 if row['first_any']>='2026-01-01':assert expected[loose[k][0]]['date'][:10]>='2026-01-01'
print('Confirmed',len(expected),'file versions,',len(seen),'pairs, no early DOI/PMID retraction hits for the late-entry cohort.')
