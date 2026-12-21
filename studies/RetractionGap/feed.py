"""Reconstruct candidate presence by commit using only the public Crossref data repository."""
from sample import *
import subprocess,io,time
import pyarrow as pa,pyarrow.csv as pac,pyarrow.compute as pc
tip='1dbe1d041cfe4962a22b2e1a0c3bb8188bd40107'
git=['git','--git-dir=source.git']
def call(*args):return subprocess.check_output(git+list(args))
def history():
 rows=call('log','--first-parent','--reverse','--format=%H %ct',tip,'--','retraction_watch.csv').decode().splitlines()
 return [(item.split()[0],dt.datetime.fromtimestamp(int(item.split()[1]),tz=dt.timezone.utc).isoformat())for item in rows]
fields=['Record ID','OriginalPaperDOI','RetractionDOI','OriginalPaperPubMedID','RetractionPubMedID','RetractionNature','RetractionDate']
keys=['rid','orig_doi','notice_doi','original','notice']
subset='--subset' in sys.argv
cand=read('candidates.csv'if subset else'pool.csv')
indexes=[{val[k]:val['original']for val in cand}for k in keys]
assert all(len(ix)==len(cand) for ix in indexes)
# Include matches even when an identifier is found on the other side of the notice.
assert not indexes[1].keys()&indexes[2].keys() and not indexes[3].keys()&indexes[4].keys()
indexes[1].update(indexes[2]);indexes[2]=indexes[1];indexes[3].update(indexes[4]);indexes[4]=indexes[3]
masks=[pa.array(list(idx))for idx in indexes]
def scan(b):
 head=b[:b.index(b'\n')].decode('utf-8-sig').strip().split(',')
 resolve={a.lower().replace(' ',''):a for a in head}
 actual=[resolve[k.lower().replace(' ','')]for k in fields]
 table=pac.read_csv(pa.BufferReader(b),read_options=pac.ReadOptions(block_size=4<<20),parse_options=pac.ParseOptions(newlines_in_values=True),convert_options=pac.ConvertOptions(column_types={f:pa.string()for f in actual},include_columns=actual,strings_can_be_null=False))
 cols=list(table.columns);n=len(table)
 r=cols[5];dates=pc.utf8_slice_codeunits(pc.list_element(pc.split_pattern(cols[6],pattern=' '),0),-4)
 rt=pc.equal(r,'Retraction')
 years={i:int(pc.sum(pc.and_(rt,pc.equal(dates,str(i)))).as_py())for i in [2023,2024,2025,2026]}
 match=None
 for i in range(5):
  col=pc.utf8_trim_whitespace(cols[i])
  if i in (1,2):col=pc.utf8_lower(col)
  cols[i]=col;hit=pc.is_in(col,value_set=masks[i])
  match=hit if match is None else pc.or_(match,hit)
 hits=collections.defaultdict(set)
 for j,row in enumerate(zip(*[pc.filter(c,match).to_pylist()for c in cols])):
  mapping={a.get(v)for a,v in zip(indexes,row[:5])}-{None}
  for m in mapping:
   hits[m].add('any')
   if row[0]==next_by_id[m]['rid']:hits[m].add('id')
   if row[1]==next_by_id[m]['orig_doi']:hits[m].add('doi')
   if row[3]==m:hits[m].add('pmid')
   if row[5]=='Retraction' and row[1]==next_by_id[m]['orig_doi'] and row[3]==m:hits[m].add('strict')
 return dict(rows=n,total=int(pc.sum(rt).as_py()),r2023=years[2023],r2024=years[2024],r2025=years[2025],r2026=years[2026]),hits
next_by_id={r['original']:r for r in cand}
def run():
 snapshots=history()
 result=Path('history' if subset else 'fullscan');result.mkdir(exist_ok=True)
 print('scanning',len(snapshots),snapshots[0],snapshots[-1],flush=True)
 proc=subprocess.Popen(git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 records=[];codes=collections.defaultdict(lambda:collections.defaultdict(list))
 for i,(sha,date)in enumerate(snapshots):
  f=result/(sha+'.json')
  if not f.exists():
   proc.stdin.write((sha+':retraction_watch.csv\n').encode());proc.stdin.flush()
   obj,typ,size=proc.stdout.readline().split();assert typ==b'blob'
   raw=proc.stdout.read(int(size));assert proc.stdout.read(1)==b'\n'
   stats,hits=scan(raw);stats.update(date=date,commit=sha,sha256=hashlib.sha256(raw).hexdigest())
   data=[stats,{k:sorted(v)for k,v in hits.items()}];f.write_text(json.dumps(data))
  stats,hits=json.loads(f.read_text());records.append(stats)
  for m,keys in hits.items():
   for key in keys:codes[m][key].append(i)
  if i%30==0:print(i,date,len(hits),flush=True)
 proc.stdin.close();assert proc.wait()==0
 assert all(records[i]['date']<=records[i+1]['date']for i in range(len(records)-1))
 for d,s,h in json.load(open('checkpoints.json')):
  assert any(a['commit']==s and a['sha256']==h for a in records)
 save('feed.csv',records);summary=[]
 for r in cand:
  m=r['original'];item={'original':m}
  for k in ['any','id','doi','pmid','strict']:
   events=codes[m][k]
   assert events and events[-1]==len(records)-1
   start=events[0];item['first_'+k]=records[start]['date'][:10];item['interruptions_'+k]=events[-1]-start+1-len(events)
   if k=='any':item['prior']=records[start-1]['date'][:10] if start else ''
  summary.append(item)
 save('entry.csv' if subset else 'pool_dates.csv',summary)
 print('Candidate records',len(summary),'first before 2026',sum(r['first_any']<'2026'for r in summary),'any interruptions',sum(r['interruptions_any']>0 for r in summary))
if __name__=='__main__':run()
