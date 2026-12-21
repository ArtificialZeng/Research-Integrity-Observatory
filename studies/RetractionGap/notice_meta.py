from epmc import *
def full():
 z=read('pool.csv');small=read('candidates.csv')
 target=sorted({r['notice']for r in z}-{r['notice']for r in small})
 m=metadata([r[k]for r in small for k in ['original','notice']])
 for i in range(0,len(target),30):
  ids=target[i:i+30]
  key=hashlib.sha256(','.join(ids).encode()).hexdigest()[:14]
  j=get('SRC:MED AND ('+' OR '.join('EXT_ID:'+k for k in ids)+')','notice'+key,'core')
  if j:m.update({r['id']:r for r in j['resultList']['result']})
  print(i,len(m),flush=True)
 return m
if __name__=='__main__':print('metadata',len(full()))
