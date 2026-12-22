#!/usr/bin/env python3
"""Write the signed daily file for every COMPLETED UTC day that has none (cl-6.observability, 12 to 14 Dec 2026).
  python3 -I obs_daily_missing.py <private data vault dir> <out dir (data/views)> <signing key PEM> --drained <UTC time the drain finished, e.g. 2026-12-14T10:55Z> [--empty-from YYYY-MM-DD]
Run straight after a drain made with --no-public; pass the time that drain finished. Rules (cl-6.website 14 Dec): a file is written only for a day that ended before --drained,
so only after the drain for that day has run; never the day in progress; never overwrites; with --empty-from, a completed day with NO record gets an explicit zero-count file
(views.total 0, classes all 0, nothing under paths or referrers), from that date on, nothing before it. A day with records gets its normal file. Writes nothing to any vault.
Prints each new file's path and sha256 (counts only are ever to be sent on)."""
import sys,os,subprocess,time,datetime
a=sys.argv[1:]
def opt(name):
    if name in a:
        i=a.index(name); v=a[i+1]; del a[i:i+2]; return v
    return None
drained=opt('--drained'); empty_from=opt('--empty-from')
v2=['--v2'] if '--v2' in a else []
if v2: a.remove('--v2')
if not drained: sys.exit('refused: --drained <UTC time the drain finished> is required (a day is written only after the drain for that day has run)')
data,out,key=a[:3]
here=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(here,'obs'))
import obs_lets as lets
D=lambda s: datetime.date.fromisoformat(s)
dr=datetime.datetime.strptime(drained,'%Y-%m-%dT%H:%MZ')
today=datetime.datetime.now(datetime.timezone.utc).date()
if dr.date()>today or dr>datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)+datetime.timedelta(minutes=5): sys.exit('refused: --drained is in the future')
have={d for d,_ in lets.all_hours(data)}
cand=set(have)
if empty_from:
    day=D(empty_from)
    while day<today: cand.add(day.isoformat()); day+=datetime.timedelta(days=1)
todo=[]
for d in sorted(cand):
    if empty_from is None and d not in have: continue
    if empty_from and d<empty_from: continue
    end=datetime.datetime.combine(D(d)+datetime.timedelta(days=1),datetime.time.min)
    if D(d)>=today or end>dr or os.path.exists(f'{out}/{d}.json'): continue
    todo.append(d)
print('days with records:',len(have),'| completed days to write:',todo or 'none')
for d in todo:
    r=subprocess.run([sys.executable,'-I',os.path.join(here,'obs_daily.py'),'--from-data',data,*v2,'-',d,out,key])
    if r.returncode not in (0,3): sys.exit(r.returncode)
