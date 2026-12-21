"""Independent Python CSV verification of the membership of each pair in every Git export."""
from verify import *
import io,subprocess
git=['git','--git-dir=source.git']
table=read('feed.csv')
people=index('pool')
crosswalk={v[key]:k for k,v in people.items()for key in ('original','notice','orig_doi','notice_doi')}
ids={v['rid']:k for k,v in people.items()}
assert len(crosswalk)==4*1485 and len(ids)==1485
expected=[set()for r in table]
for r in read('spans.csv'):
 if r['identifier']=='any':
  for i in range(int(r['start']),int(r['end'])+1):expected[i].add(r['original'])
log=subprocess.check_output(git+['log','--reverse','--first-parent','--format=%H %ct',table[-1]['commit'],'--','retraction_watch.csv']).decode().splitlines()
assert len(log)==len(table)
proc=subprocess.Popen(git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for i,(x,l) in enumerate(zip(table,log)):
 c,t=l.split()
 assert c==x['commit'] and x['date']==dt.datetime.fromtimestamp(int(t),dt.timezone.utc).isoformat()
 proc.stdin.write((c+':retraction_watch.csv\n').encode());proc.stdin.flush()
 size=int(proc.stdout.readline().split()[2]);b=proc.stdout.read(size);assert proc.stdout.read(1)==b'\n'
 assert hashlib.sha256(b).hexdigest()==x['sha256']
 reader=csv.reader(io.TextIOWrapper(io.BytesIO(b),encoding='utf-8-sig',errors='surrogateescape',newline=''))
 head=next(reader)
 assert [head[m].replace(' ','').lower()for m in (0,11,12,14,15)]==['recordid','retractiondoi','retractionpubmedid','originalpaperdoi','originalpaperpubmedid'],(i,head)
 add=set()
 for r in reader:
  if not r:continue
  add.add(ids.get(r[0].strip()))
  add.add(crosswalk.get(r[11].strip().lower()))
  add.add(crosswalk.get(r[12].strip()))
  add.add(crosswalk.get(r[14].strip().lower()))
  add.add(crosswalk.get(r[15].strip()))
 add.discard(None)
 assert add==expected[i],(i,add^expected[i])
 if not i%40:print(i,len(add),flush=True)
proc.stdin.close();assert proc.wait()==0
print('Verified all',len(expected)*len(people),'pair-by-commit membership checks')
