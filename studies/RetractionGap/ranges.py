"""Encode all observed membership intervals, without storing the underlying text fields."""
from sample import *
def intervals(rows):
 groups=collections.defaultdict(list)
 for j,item in enumerate(rows):
  st,hits=json.load(open('fullscan/'+item['commit']+'.json'))
  assert all(str(v)==item[k]for k,v in st.items())
  for k,types in hits.items():
   for t in types:
    r=groups[(k,t)]
    if r and r[-1][1]+1==j:r[-1][1]=j
    else:r.append([j,j])
 return [dict(original=k,identifier=t,start=l,end=h) for (k,t),ranges in sorted(groups.items())for l,h in ranges]
if __name__=='__main__':save('spans.csv',intervals(read('feed.csv')))
