"""Generate compact evidence from current Crossref REST and Europe PMC. Only metadata fields are exported."""
from archive_check import *
def build():
 from mark import path,targets,pool
 import sys
 sys.path.insert(0,str(base))
 from assemble import meta
 m=meta()
 os.chdir(root)
 old=read('historical.csv')
 for v in old:
  r=m[v['pmid']] if v['pmid']in m else None
  v['current_types']='|'.join(r['pubTypeList']['pubType'])if r else ''
  v['current_revision']=r.get('dateOfRevision','')if r else ''
 write('comparison.csv',old)
 data=[]
 for k in targets:
  o,n=[json.load(open(path/(k+'_'+s+'.json')))['message']for s in ['orig','notice']]
  row=pool[k]
  assert o['DOI'].lower()==row['orig_doi'] and n['DOI'].lower()==row['notice_doi']
  def get(msg,key,d):
   a={i['source']:i for i in msg[key] if i['type']=='retraction' and i['DOI'].lower()==d}
   assert a['retraction-watch']['record-id']==row['rid']
   return {k:x['updated']['date-time'][:10]for k,x in a.items()}
  f=get(n,'update-to',row['orig_doi']);r=get(o,'updated-by',row['notice_doi'])
  assert f==r and row['date']==f['retraction-watch']
  data.append(dict(**row,notice_created=n['created']['date-time'][:10],notice_deposited=n['deposited']['date-time'][:10],publisher_date=f.get('publisher',''),rw_date=f['retraction-watch'],notice_hash=dig((path/(k+'_notice.json')).read_bytes()),article_hash=dig((path/(k+'_orig.json')).read_bytes())))
 write('crossref.csv',data)
def verify():
 check()
 now=read('comparison.csv');raw=read('historical.csv')
 assert [{k:r[k]for k in raw[0]}for r in now]==raw
 assert all('Retraction Notice'in a['current_types']for a in now if a['role']=='notice')
 u=next(r for r in now if r['pmid']=='39983466')
 assert u['current_revision']=='2025-04-29' and u['archived_types']=='Published Erratum'
 pairs={r['original']:r for r in read('crossref.csv')}
 samples=read('story_cases.csv')
 assert len(samples)==25 and len(pairs)==23
 assert {r['original']for r in samples}==set(pairs)
 assert all(r['notice_created']<s['received']and r['notice_deposited']<s['first'] and r['rw_date']==s['notice_date'] for s in samples for r in [pairs[s['original']]])
 assert sum(bool(r['publisher_date'])for r in pairs.values())==12
 assert sum(bool(pairs[s['original']]['publisher_date'])and pairs[s['original']]['notice_deposited']<s['received']for s in samples)==6
 assert len({r['original'] for r in now}&set(pairs))==1
 print('Crossref DOI pairs',len(pairs),'with separate publisher links',sum(bool(r['publisher_date'])for r in pairs.values()))
def live():
 import time,requests,urllib.parse
 for row in read('crossref.csv'):
  for side,key,other in [('orig','updated-by','notice'),('notice','update-to','orig')]:
   time.sleep(1)
   a=requests.get('https://api.crossref.org/works/'+urllib.parse.quote(row[side+'_doi'],safe='/'),timeout=(10,40))
   a.raise_for_status();r=a.json()['message']
   assert r['DOI'].lower()==row[side+'_doi']
   links={v['source']:v for v in r[key] if v['type']=='retraction' and v['DOI'].lower()==row[other+'_doi']}
   assert links['retraction-watch']['record-id']==row['rid']
   assert links['retraction-watch']['updated']['date-time'][:10]==row['rw_date']
   assert links.get('publisher',{}).get('updated',{}).get('date-time','')[:10]==row['publisher_date']
   if side=='notice':assert (r['created']['date-time'][:10],r['deposited']['date-time'][:10])==(row['notice_created'],row['notice_deposited'])
  print('Confirmed current source fields',row['original'],flush=True)
if __name__=='__main__':
 if '--rest'in sys.argv:live()
 if '--collect'in sys.argv:build()
 verify()
