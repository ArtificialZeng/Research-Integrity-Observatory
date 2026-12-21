"""Package the closed, verified 327-pair and January–June checks independently of subsequent queries."""
from case_test import *
import zipfile,tempfile,subprocess
out=base.parents[2]/'outputs' if base.name=='integrity' and base.parent.name=='headline' else base/'rebuilt'
out.mkdir(exist_ok=True)
def story():
 pool=index('pool');a=index('pool_dates');meta=index('checked327');allmeta=index('notices');feed=read('feed.csv')
 summary,examples,prior=pilot(True)
 stats=exam()[0]
 assert pilot()[0]==dict(queried=82,edges=112,open_xml=44,examples=9,distinct_originals=8,distinct_citing=9,warning=2,prior=7)
 assert stats['prefix_removed']==['10.3892',239,1385] and stats['dips']==6 and stats['late_index']['at_least_180']==325
 assert sum(days(a[k]['prior'],r['date'])>=180 for k,r in pool.items())==369
 assert sum(days(a[k]['prior'],r['first_indexed'])>=180 for k,r in meta.items())==325
 spans={(r['original'],r['identifier']):int(r['start'])for r in reversed(read('spans.csv'))}
 commits=[[i['date'][:10],i['commit']]for i in feed]
 items=[]
 for k,r in pool.items():
  i=spans[k,'any'];j=spans[k,'strict'];gap=days(a[k]['first_any'],r['date'])
  items.append([k,r['notice'],r['orig_doi'],r['notice_doi'],r['date'],allmeta[k]['indexed'] if allmeta[k]['notice_doi']==r['notice_doi']else '',i-1,i,gap,j, days(a[k]['first_any'],allmeta[k]['indexed']) if allmeta[k]['notice_doi']==r['notice_doi']else None])
 items.sort(key=lambda r:-r[8]);assert len(items)==1485
 ex=[[r[k]for k in ['original','citing','pmcid','received','accepted','online','bib_id','warning_in_ref']]for r in examples]
 assert ex[0][0]=='22134754'
 copy={
 'over':['科研诚信调查　/　数据截至 2026 年 12 月 18 日','RESEARCH INTEGRITY　/　FEED THROUGH 18 DEC 2026'],
 'title':['上半年撤稿的论文中，327 篇到年底仍未出现在一份公开撤稿表中','327 first-half retractions were still absent from a public feed at year-end'],
 'intro':['我们追踪了 1,485 对原文和撤稿通知，表内撤稿日期都在 2025 年上半年。直到当年最后一次更新，Crossref 发布的 Retraction Watch 公共 CSV 仍找不到其中 327 对的相关标识。同期，Europe PMC 已收录这 327 份通知中的 321 份。','We followed 1,485 article and notice pairs with retraction dates in the first half of 2025. In the final 2025 export of Crossref’s Retraction Watch CSV, identifiers for 327 pairs were still absent. Europe PMC had already indexed 321 of those notices.'],
 'metricA':['按表内日期','Recorded date'],
 'metricB':['按通知收录日','Index date'],
 'cross':['以 Europe PMC 首次收录通知为起点，排除 1 份 DOI 不一致的通知后，1,484 对的中位间隔为 52 天。其中 365 对相隔至少 180 天，124 对至少 365 天。也有 31 对是这份 CSV 更早，另有 6 对在同一天。','Starting at Europe PMC’s first index date and excluding one notice with a different DOI leaves 1,484 pairs. The median gap is 52 days. For 365 pairs the gap is at least 180 days, including 124 at a year or more. The CSV came first for 31 pairs. Six were on the same day.'],
 'measure':['从表内撤稿日期到首次出现','Recorded date to first appearance'],
 'source':['从表内撤稿日算到最早匹配的标识，中位间隔为 70 天，160 对相隔至少 365 天。数据覆盖 563 次公开文件变更。','From the recorded date to the earliest matching identifier, the median gap was 70 days. For 160 pairs, it was at least 365 days. We checked 563 public file changes.'],
 'warning':['调查只追踪这份公开 CSV。出版社网页、其他数据库和文献管理工具可能更早提示撤稿。现有的收录日期也不能证明撤稿标签当时已显示。仅凭这些记录，无法确定用户看到了什么，也无法断定时间差由谁造成。','This audit tracks one CSV. Publishers, other indexes and reference managers may have displayed warnings earlier. An index date cannot establish when a label was shown. These records cannot establish what readers saw or who caused a delay.'],
 'check':['在等待收录的这段时间里，出现了哪些引用？','What was published in the gap?'],
 'how':[f"找到 {summary['examples']} 条满足严格时序的引用，来自 {summary['distinct_citing']} 篇论文，涉及 {summary['distinct_originals']} 篇撤稿原文。期刊收到这些稿件时，相关撤稿通知已经上线并被 Europe PMC 收录。论文发表时，这份 CSV 仍未匹配到相应标识。选择案例可查看来源。",f"We verified {summary['examples']} references in {summary['distinct_citing']} citing papers to {summary['distinct_originals']} retracted originals. Journals received the citing manuscripts after the relevant notices were online and indexed by Europe PMC. Each paper appeared before an identifier matched in this CSV. Select a case to inspect the sources."],
 'scope':['我们检索了年末缺席的全部 327 对记录，得到截至 2025 年底的 463 条引用关联，来自 460 篇文献。按日期、开放获取、标识和文献类型等条件筛选后，逐条查验了 194 条关联，涉及 193 份开放全文。','We searched for citations through the end of 2025 for all 327 pairs missing at year-end. Europe PMC returned 463 links from 460 documents. After filters on dates, access, identifiers and publication type, we checked 194 links in 193 open full texts.'],
 'receipt':[f"我们核对期刊收稿、接受和上线日期，要求同一条参考文献同时匹配 DOI 和 PubMed 编号。另有 {summary['prior']} 条关联通过标识和日期完整性检查，但收稿时间不晚于通知上线或收录，因而排除。最先查完的一、二月子组有 82 对，含 9 个入选案例，已计入上文总数。",f"We required receipt, acceptance and online dates and matched both DOI and PMID within one reference. Another {summary['prior']} links passed the identifier and date completeness checks but failed the receipt-date test. The first audit of 82 January and February pairs yielded nine examples, included in the totals above."],
 'timing':['25 条引用中，17 条所在稿件的收稿时间比通知上线和被收录的时间都晚至少 30 天。15 条在公开表首次匹配前至少 180 天就已经发表。同一篇论文引用了两篇不同的撤稿原文，所以论文数比引用数少 1。','For 17 of the 25 references, receipt came at least 30 days after both notice publication and indexing. For 15, the citing article appeared at least 180 days before the first feed match. One paper cited two different retracted originals.'],
 'contra':[f"引用未必表示支持。入选参考文献中，{summary['warning']} 条现在含撤稿相关字样，这些字样也可能是后来加上的。无法根据其他条目推断作者不知情。这个子组不能用来估算全部撤稿论文的引用率。",f"A citation can be critical. In {summary['warning']} of the qualifying references, the entry now includes a retraction-related term, possibly added later. Its absence elsewhere cannot establish what authors knew. This selected group cannot establish a population citation rate."],
 'other':['在这份表之外，当时有哪些提示？','What evidence survives outside this feed?'],
 'history':['我们检查了一份第三方 PubMed 元数据存档。它的 Git 提交日期为 2025 年 4 月 1 日。定向查找的 40 MB 区段里，6 条记录当时已有明确的撤稿类型标记，而相关标识到 2026 年才在这份 CSV 中首次匹配。其中 5 条是通知，1 条是原文。','A third-party mirror of PubMed metadata has a Git commit dated April 1, 2025. In a targeted 40 MB segment, five notices and one original already carried explicit retraction types, although their identifiers first appeared in the CSV in 2026.'],
 'difference':['同一区段还有 4 份通知的标题以“Retraction notice”开头，类型却是“Published Erratum”（勘误）。4 篇对应原文也没有撤稿类型标记。目前 Europe PMC 已把这 4 份通知全部列为撤稿通知。这是一个定向样本，不能推算总体差错率。','In the same segment four notices began with “Retraction notice” but carried the type “Published Erratum”. Their four original records also lacked a retraction type. Europe PMC now lists all four as retraction notices. This targeted sample cannot estimate an error rate.'],
 'overlap':['其中一份通知的编号为 39983466。存档提交早于一篇引用论文的收稿日（2025 年 5 月 19 日）。这篇论文的参考文献如今也包含撤稿字样。镜像、网站和期刊页面的显示可能不同，不能据此判断作者当时看到了什么。','For notice 39983466 the mirror commit predates receipt of a citing manuscript on May 19, 2025. Its reference entry now includes a retraction term. A mirror cannot establish what a particular site displayed or what an author saw.'],
 'crosscheck':['我们还逐对检查了 23 篇原文和通知的 Crossref 记录。12 对现在另有出版社提供的撤稿关联。其中 6 对的通知最近一次存入日期早于相应论文的收稿日。这个时间属于整份元数据，不能据此断定某一字段在当天已经可见。','We also checked the Crossref records in both directions for all 23 distinct pairs. Twelve now have an additional retraction link from the publisher. For six, the most recent notice deposit predates receipt of the citing paper. The deposit date refers to the record as a whole and cannot date a specific field.'],
 'searchtitle':['查找 1,485 对记录中的任意一对','Look up any of the 1,485 pairs'],
 'hint':['输入原文或通知的 DOI、PubMed 编号，或在下拉列表中选择。列表按相隔天数从长到短排列。搜索只在本页本地数据中进行。','Enter a DOI or PMID for either document or select a pair, ordered by gap length. Searches run locally within this page.'],
 'ident':['使用 UTC 提交日期。两次提交之间没有额外观测，链接指向具体文件版本。一份通知的 DOI 不一致，未显示收录日。','Dates use UTC commits. There is no observation between file changes. Version links identify the exact files. One notice’s index date was omitted because its DOI differs.'],
 'annual':['把不同年份的年末数字拼起来，会看到相反趋势','Mixing year-end snapshots reverses the comparison'],
 'rise':['将样本扩展到表内全部标为撤稿的记录，按撤稿日期所在年份计数。如果只保存各年年末的当年总数，会看到 2025 年增加。若在同一份较新文件里重算两年，方向相反。','Now count all rows labelled Retraction, by the year of the recorded notice date. Keeping only each year’s initial year-end total would suggest an increase in 2025. Recounting both years in the same later file gives a decline.'],
 'trend':['从 2025 年最后一次更新起，连续 241 份文件中，按同一份文件比较，2025 年记录数始终少于 2024 年。这些总数含批量通知和缺少 DOI 的记录。两年可补录的时间不同，也没有按发文量归一，无法说明撤稿率升降。','In all 241 exports from the final 2025 update onward, 2025 had fewer records than 2024 when both years were counted in the same file. Totals include bulk notices and records without DOIs. Follow-up differs and the counts have no publication denominator, so they cannot establish a change in retraction rates.'],
 'limits':['如何复算，结论有多稳？','How robust is the comparison?'],
 'pool':['从 2026 年 12 月 18 日快照回溯。要求原文和通知各有格式合格、在各自字段中唯一的 DOI 与 PMID，排除日期不明及更新标记。同一通知对应多篇原文的情况通常不在其中。这个筛选偏向有完整生物医学索引的期刊，不能代表所有科研领域。','We worked back from 18 December 2026. Original and notice identifiers had to be well formed and unique within their DOI and PMID columns. We excluded unknown-date and update flags. Shared notices are generally excluded. These filters favor journals with complete biomedical indexing.'],
 'priorwork':['已有研究比较过历史快照。这里逐次追踪原文、通知和记录编号，任一标识出现就停止计时。改成要求原文 DOI、PMID 和撤稿状态同时匹配，至少相隔 180 天的记录从 371 对变为 374 对。','Earlier work compared historical snapshots. We tracked every file change and stopped the clock at the first matching record number, DOI or PMID. Requiring the article DOI, PMID and retraction status together changes the 180-day count from 371 to 374.'],
 'round':['首次匹配与上一份未匹配文件最多相隔 5 天。即使只算到上一份文件，按表内日期仍有 369 对相隔至少 180 天。若要求表内日期、通知首发日和上线日三者一致，896 对中有 240 对在通知收录至少 180 天后才首次匹配。','Each first match follows the previous export by at most five days. Using the preceding export still leaves 369 gaps of at least 180 days from the recorded date. Among 896 pairs with matching recorded, first publication and electronic dates, 240 first appear at least 180 days after indexing.'],
 'warned':['年末缺席的记录分属 20 个原文 DOI 前缀。剔除其中数量最多的前缀后，仍有 239 对在 1,385 对中到次年才出现。一个前缀未必只对应一家出版机构。','The late entries span 20 original DOI prefixes. Removing the largest contributor leaves 239 late entries among 1,385 pairs. A DOI prefix need not identify a single publisher.'],
 'credit':['来源为 Crossref 公开的 Retraction Watch 数据、Europe PMC 元数据和开放文章 XML。分析、筛选和翻译由本项目完成。','Sources include Crossref’s Retraction Watch data, Europe PMC metadata and open-access article XML. The calculations, filters and translations are our own.']}
 data=json.dumps(dict(items=items,examples=ex,commits=commits,copy=copy),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 return Path('story.html').read_text().replace('@data',data).encode(),stats,summary
def export():
 page,stats,summary=story()
 files={k:Path(k).read_bytes()for k in 'archive_check.py compare.py historical.csv segments.csv comparison.csv crossref.csv story_cases.csv source_check.py epmc.py open_dates.py interval_check.py publish.py story.html sample.py feed.py replica.py ranges.py verify.py case_test.py pool.csv pool_dates.csv candidates.csv feed.csv spans.csv checked327.csv checkpoints.json case_queries.csv case_edges.csv all_edges.csv all_queries.csv examples.py assemble.py queries.csv citations.csv xml_check.csv notices.csv notice_meta.py board_data.py'.split()}
 files['cases.json']=json.dumps(summary,indent=2).encode()
 files['RetractionGap.html']=page;files['summary.json']=json.dumps(stats,indent=2).encode()
 files['README.md']=Path('README.md').read_bytes()
 files['SHA256SUMS']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n'for k,v in sorted(files.items())).encode()
 target=out/'RetractionGap-evidence.zip'
 with tempfile.TemporaryDirectory(dir=base)as td:
  archive=Path(td)/'bundle.zip'
  with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as f:
   for k,b in files.items():f.writestr('RetractionGap/'+k,b)
  with zipfile.ZipFile(archive)as f:assert f.testzip()==None;f.extractall(td)
  for script in ['verify.py','case_test.py','compare.py']:
   subprocess.run([sys.executable,script],cwd=Path(td)/'RetractionGap',stdout=subprocess.DEVNULL,check=True)
  target.write_bytes(archive.read_bytes())
 (out/'RetractionGap.html').write_bytes(page);print(len(page),target.stat().st_size,summary)
if __name__=='__main__':export()
