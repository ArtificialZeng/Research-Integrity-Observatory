"""Europe PMC public bibliographic metadata. Cache replies locally, omit abstracts from exports."""
from sample import *
import requests,time,threading,concurrent.futures
api='https://www.ebi.ac.uk/europepmc/webservices/rest/search'
cache=base/'cache'
cache.mkdir(exist_ok=True)
slots=threading.local()
lock=threading.Lock();nexttime=0.
def get(query,name,kind='lite'):
 global nexttime
 dest=cache/(name+'.json')
 if dest.exists():
  j=json.load(open(dest));assert j['request']['queryString']==query
  return j
 if not hasattr(slots,'s'):
  slots.s=requests.Session();slots.s.headers.update({'User-Agent':'Research-index-audit/1.0 (public bibliographic metadata)'})
 for n in range(3):
  try:
   with lock:
    time.sleep(max(0,nexttime-time.time()));nexttime=time.time()+0.7
   resp=slots.s.get(api,params={'query':query,'format':'json','resultType':kind,'pageSize':1000},timeout=(12,35))
   if resp.status_code==429:time.sleep(40);continue
   resp.raise_for_status();j=resp.json()
   assert j['request']['queryString']==query
   if j['hitCount']!=len(j['resultList']['result']):raise ValueError('Pagination needed')
   dest.with_suffix('.tmp').write_bytes(resp.content);dest.with_suffix('.tmp').replace(dest)
   return j
  except Exception as e:
   print(name,type(e).__name__,str(e)[:108],flush=True);time.sleep(2*(n+1))
 return None
def metadata(ids,tag='meta'):
 ids=sorted(set(ids))
 chunks=[ids[i:i+30]for i in range(0,len(ids),30)]
 def row(p):
  key=hashlib.sha256(','.join(p).encode()).hexdigest()[:14]
  j=get('SRC:MED AND ('+' OR '.join('EXT_ID:'+k for k in p)+')',tag+key,'core')
  return [] if not j else j['resultList']['result']
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  return {r['id']:r for a in pool.map(row,chunks) for r in a}
def ref(r):
 m=r['original']
 q='CITES:'+m+'_MED AND FIRST_PDATE:['+r['date']+' TO 2025-12-31] AND SRC:MED'
 return get(q,'cit'+m)
if __name__=='__main__':
 z=read('candidates.csv')
 m=metadata([r[k]for r in z for k in ['original','notice']])
 print('metadata',len(m),'expected',2*len(z),flush=True)
 if not m:raise SystemExit('no metadata')
 c=set();count=0;failed=0
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  for i,j in enumerate(pool.map(ref,z),1):
   if not j:failed+=1;continue
   count+=j['hitCount']
   c.update(r['id']for r in j['resultList']['result'])
   if i%25==0:print('processed',i,'failed',failed,'links',count,'unique',len(c),flush=True)
 inc=metadata(c,'check')
 print('citing',len(inc),'of',len(c),'failed',failed,flush=True)
