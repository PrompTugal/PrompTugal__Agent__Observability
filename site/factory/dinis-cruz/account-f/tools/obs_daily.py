#!/usr/bin/env python3
"""One day's public aggregate, schema v1 (cl-6.observability, 12 Dec 2026). From the public vault's <day>/day.json (counts only).
  python3 -I obs_daily.py <vault clone dir> <day> <out dir> <signing key PEM>
views.total counts readers only: crawlers, synthetic (test) and team traffic are reported apart in classes and never in total.
A path or referrer host with fewer than 5 reader views in the day folds into 'other'. Signed with the agent's own P-256 key
(ECDSA, SHA-256) over the canonical JSON of the file without 'sig' (sorted keys, compact separators, UTF-8)."""
import json,sys,subprocess,base64,hashlib,os,tempfile
vault,day,out,key=sys.argv[1:5]; MIN=5
d=json.load(open(f'{vault}/{day}/day.json'))
paths=sorted(((p['path'],p['views'].get('readers',0)) for p in d['pages']),key=lambda x:(-x[1],x[0]))
keep=[(p,n) for p,n in paths if n>=MIN]; fold=[(p,n) for p,n in paths if 0<n<MIN]
refs=sorted(((h,n) for h,n in d['referrers']),key=lambda x:(-x[1],x[0]))
rkeep=[(h,n) for h,n in refs if n>=MIN]; rfold=[(h,n) for h,n in refs if n<MIN]
t=d['totals']
doc={'v':1,'day':day,'generated':d['computed'],'source':'public vault 34jzubyc, '+day+'/day.json, drained by cl-6.observability',
 'min_count':MIN,
 'views':{'total':t['readers']['views'],
          'by_path':[{'path':p,'views':n} for p,n in keep],
          'by_referrer_host':[{'host':h,'views':n} for h,n in rkeep],
          'other':{'paths':len(fold),'path_views':sum(n for _,n in fold),'referrers':len(rfold),'referrer_views':sum(n for _,n in rfold)}},
 'classes':{k:t[k]['views'] for k in ('readers','crawlers','synthetic','team')}}
# cl-6.rights (12 Dec 2026, 03:07Z): daily files may publish country only, never the time-zone name or the browser language. This tool
# never reads those fields; this guard refuses to write a file whose shape or text says otherwise.
import re
assert set(doc)=={'v','day','generated','source','min_count','views','classes'}, 'unexpected top-level field'
assert not re.search(r'time ?zone|"tz"|lang(uage)?|\b(Europe|America|Asia|Africa|Atlantic|Pacific)/[A-Z]',json.dumps(doc),re.I), 'a time zone or language must not be published'
canon=json.dumps(doc,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
with tempfile.NamedTemporaryFile(delete=False) as f: f.write(canon); tmp=f.name
sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',key,tmp]); os.unlink(tmp)
pub=subprocess.check_output(['openssl','pkey','-in',key,'-pubout','-outform','DER'])
doc['sig']={'alg':'ecdsa-p256-sha256','key':'sha256:'+hashlib.sha256(pub).hexdigest()[:16],'over':'canonical JSON of this file without sig (sorted keys, compact, UTF-8)','value':base64.b64encode(sig).decode()}
os.makedirs(out,exist_ok=True); fn=f'{out}/{day}.json'
open(fn,'w').write(json.dumps(doc,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
print(fn,hashlib.sha256(open(fn,'rb').read()).hexdigest(),'total',doc['views']['total'],'paths',len(keep),'folded',len(fold))
