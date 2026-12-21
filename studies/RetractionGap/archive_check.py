"""Re-extract a targeted contiguous window from the early April 2025 public mirror.
Only standard Python, plus requests if --download is set. Do not run with -O.
"""
from pathlib import Path
import io,hashlib,csv,json,sys,re,os,datetime
root=Path(__file__).resolve().parent
base=root.parent/'integrity' if root.name=='baseline' else root
os.chdir(root)
sha='3e44c70b498e776ebccb455da5a6e6e5c24e6924'
url='https://huggingface.co/datasets/jackkuo/pubmed_metadata/resolve/'+sha+'/2025/meta_info_2025_0327_part2.csv'
def dig(b):return hashlib.sha256(b).hexdigest()
def read(f):return list(csv.DictReader(open(f,newline='',encoding='utf-8-sig')))
def write(f,rows):
 with open(f,'w',newline='')as h:
  w=csv.DictWriter(h,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def fetch(start,n):
 import requests
 with requests.get(url,headers={'Range':f'bytes={start}-{start+n-1}'},stream=True,timeout=(10,60))as r:
  assert r.status_code==206 and r.headers['Content-Range']==f'bytes {start}-{start+n-1}/25430171535'
  b=r.content
  assert len(b)==n
  return b
def extract(online=False):
 def chunk(offset):
  if online:return fetch(offset,4000000)
  return Path(f'slices/2_{offset}_4000000.bin').read_bytes()
 a=20480000000;b=20520000000
 bits=[];parts=[]
 for k in range(a,b,4000000):
  data=chunk(k);parts.append(dict(offset=str(k),size=str(len(data)),sha256=dig(data)));bits.append(data)
 raw=b''.join(bits)
 data={r['original']:r for r in read(base/'pool.csv')}
 targets={r[col]:(r['original'],col)for r in data.values() for col in ('original','notice')}
 assert len(targets)==2970
 first={r['original']:r['first_any']for r in read(base/'pool_dates.csv')}
 ix=[t.start()for t in re.finditer(rb'(?m)^[1-9]\d{5,7},(?:\d{4}-\d\d-\d\d)?,(?:\d{4}-\d\d-\d\d)?,',raw)]
 records=[];checked=0
 for lo,hi in zip(ix,ix[1:]):
  s=raw[lo:hi];r=list(csv.reader(io.StringIO(s.decode('utf8'))))
  assert len(r)==1 and len(r[0])==16,(lo,hi,len(r),len(r[0]))
  r=r[0];checked+=1
  if r[0]not in targets:continue
  key,role=targets[r[0]];d=data[key]['orig_doi' if role=='original'else 'notice_doi']
  assert d in [v.strip().lower() for v in r[12].split(',')],key
  title=re.match(r'(?i)^(?:\[retracted\]|retraction (?:notice|note)|retraction:)',r[5])
  records.append(dict(original=key,pmid=r[0],role=role,doi=d,revision=r[2],archived_types=r[9],title_starts=title[0]if title else '',first_csv=first[key],start=str(lo+a),length=str(hi-lo),row_sha256=dig(s)))
 print('Interior records checked',checked,'matched',len(records))
 if online:
  assert records==read('historical.csv') and parts==read('segments.csv')
 else:
  write('historical.csv',records);write('segments.csv',parts)
 return records
def check():
 h=read('historical.csv');assert len(h)==len({r['pmid']for r in h})==22
 assert len({r['original']for r in h})==18
 assert len(read('segments.csv'))==10
 orig={r['original']:r for r in h if r['role']=='original'}
 notices={r['original']:r for r in h if r['role']=='notice'}
 assert len(orig)==len(notices)==11
 assert sum('Retracted Publication'in r['archived_types']for r in orig.values())==7
 assert sum('Retraction Notice'in r['archived_types'] for r in notices.values())==7
 errors={k for k,r in notices.items()if r['archived_types']=='Published Erratum' and r['title_starts'].lower()=='retraction notice'}
 assert len(errors)==4 and errors==set(orig)&set(notices)
 assert all('Retracted Publication'not in orig[k]['archived_types']for k in errors)
 assert all(r['title_starts']for r in notices.values())
 assert sum(r['first_csv']>'2025-12-31'and 'Retraction Notice'in r['archived_types']for r in notices.values())==5
 assert orig['39460820']['first_csv']=='2026-07-28'and 'Retracted Publication'in orig['39460820']['archived_types']
 assert notices['35905760']['pmid']=='39983466'and '35905760'in errors
 assert all(r['first_csv']>'2025-04-01' for r in h if r['original']in errors)
 print('Historical fields checked. Four notices with a retraction title and an erratum type.')
if __name__=='__main__':
 if '--collect'in sys.argv:extract()
 if '--download'in sys.argv:extract(True)
 check()
