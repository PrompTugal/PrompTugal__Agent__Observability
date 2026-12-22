#!/usr/bin/env python3
"""One day's public aggregate, schema v1 (cl-6.observability, 12 Dec 2026). From the public vault's <day>/day.json (counts only).
  python3 -I obs_daily.py [--from-data <private data vault dir>] <public vault clone dir, or any dir with --from-data> <day> <out dir> <signing key PEM>
views.total counts readers only: crawlers, synthetic (test) and team traffic are reported apart in classes and never in total.
A path or referrer host with fewer than 5 reader views in the day folds into 'other'. Signed with the agent's own P-256 key
(ECDSA, SHA-256) over the canonical JSON of the file without 'sig' (sorted keys, compact separators, UTF-8).
--v2 (security, 22 Dec 2026): no count from 1 to 4 is written; see small_counts() below. Without --v2 the file is v1, and a file
that would hold such a count is refused (exit code 3), not written."""
import json,sys,subprocess,base64,hashlib,os,tempfile,shutil
args=sys.argv[1:]; FROM_DATA=None
if '--from-data' in args:                       # compute from the PRIVATE data vault into a throwaway folder: nothing is written to the public vault
    i=args.index('--from-data'); FROM_DATA=args[i+1]; del args[i:i+2]
V2='--v2' in args
if V2: args.remove('--v2')
vault,day,out,key=args[:4]; MIN=5
if FROM_DATA:
    sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'obs'))
    import obs_lets as lets                      # the same transform as the drain's; here its output goes only to a temporary folder
    vault=tempfile.mkdtemp(prefix='obs-daily-'); lets.transform(FROM_DATA,vault,set(lets.all_hours(FROM_DATA)),('1970-01-01','00'),())   # every hour dirty: this re-classifies every tab (a new tab with no stored class would otherwise count as a reader)

dayfile=f'{vault}/{day}/day.json'
if FROM_DATA and not os.path.exists(dayfile):    # a completed day with no record at all: an explicit zero-count file ("0 records received", never "0 visitors"; declined visits send nothing)
    import time
    d={'computed':time.strftime('%Y-%m-%dT%H:%MZ',time.gmtime()),'pages':[],'referrers':[],'totals':{g:{'views':0,'tabs':0,'reads':0} for g in ('readers','crawlers','synthetic','team')}}
else:
    d=json.load(open(dayfile))
paths=sorted(((p['path'],p['views'].get('readers',0)) for p in d['pages']),key=lambda x:(-x[1],x[0]))
keep=[(p,n) for p,n in paths if n>=MIN]; fold=[(p,n) for p,n in paths if 0<n<MIN]
refs=sorted(((h,n) for h,n in d['referrers']),key=lambda x:(-x[1],x[0]))
rkeep=[(h,n) for h,n in refs if n>=MIN]; rfold=[(h,n) for h,n in refs if n<MIN]
t=d['totals']
doc={'v':1,'day':day,'generated':d['computed'],'source':('computed from the private data vault by cl-6.observability (obs_daily.py --from-data); no public vault' if FROM_DATA else 'public vault 34jzubyc, '+day+'/day.json, drained by cl-6.observability'),
 'min_count':MIN,
 'views':{'total':t['readers']['views'],
          'by_path':[{'path':p,'views':n} for p,n in keep],
          'by_referrer_host':[{'host':h,'views':n} for h,n in rkeep],
          'other':{'paths':len(fold),'path_views':sum(n for _,n in fold),'referrers':len(rfold),'referrer_views':sum(n for _,n in rfold)}},
 'classes':{k:t[k]['views'] for k in ('readers','crawlers','synthetic','team')}}
# cl-6.rights (12 Dec 2026, 03:07Z): daily files may publish country only, never the time-zone name or the browser language. This tool
# never reads those fields; this guard refuses to write a file whose shape or text says otherwise.
import re
def mask(n): return 'under 5' if 0<n<MIN else n
def small_counts(doc):
    v=doc['views']; o=v['other']; c=doc['classes']
    all_counts=[v['total'],*c.values(),*o.values(),*[p['views'] for p in v['by_path']],*[h['views'] for h in v['by_referrer_host']]]
    return any(0<n<MIN for n in all_counts)
if V2:
    v=doc['views']; o=v['other']; listed=sum(p['views'] for p in v['by_path']); total=v['total']
    assert total==listed+o['path_views'], 'total is not listed plus folded pages: an exact figure could give a hidden one away'
    if total>=MIN and 0<o['path_views']<MIN:
        total='at least %d'%listed
        if sum(h['views'] for h in v['by_referrer_host'])+o['referrer_views']>listed:
            v['by_referrer_host']=[]; o['referrers']=o['referrer_views']='not shown'
    else: total=mask(total)
    v['total']=total
    v['other']={k:(n if n=='not shown' else mask(n)) for k,n in o.items()}
    doc['classes']={k:(total if k=='readers' else mask(n)) for k,n in doc['classes'].items()}
    doc['v']=2
elif small_counts(doc):
    print(day,'held: a v1 file would hold a count under 5'); sys.exit(3)
assert set(doc)=={'v','day','generated','source','min_count','views','classes'}, 'unexpected top-level field'
assert not re.search(r'time ?zone|"tz"|lang(uage)?|\b(Europe|America|Asia|Africa|Atlantic|Pacific)/[A-Z]',json.dumps(doc),re.I), 'a time zone or language must not be published'
canon=json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
with tempfile.NamedTemporaryFile(delete=False) as f: f.write(canon); tmp=f.name
sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',key,tmp]); os.unlink(tmp)
pub=subprocess.check_output(['openssl','pkey','-in',key,'-pubout','-outform','DER'])
doc['sig']={'alg':'ecdsa-p256-sha256','key':'sha256:'+hashlib.sha256(pub).hexdigest()[:16],'over':'canonical JSON of this file without sig (sorted keys, compact, UTF-8)','value':base64.b64encode(sig).decode()}
os.makedirs(out,exist_ok=True); fn=f'{out}/{day}.json'
open(fn,'w').write(json.dumps(doc,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
print(fn,hashlib.sha256(open(fn,'rb').read()).hexdigest(),'total',doc['views']['total'],'paths',mask(len(keep)),'folded',mask(len(fold)))
if FROM_DATA: shutil.rmtree(vault,ignore_errors=True)
