#!/usr/bin/env python3
"""Write the signed daily file for every COMPLETED UTC day that has records in the private data vault and no file yet (cl-6.observability, 12 Dec 2026).
  python3 -I obs_daily_missing.py <private data vault dir> <out dir (data/views)> <signing key PEM>
Run after a drain made with --no-public. Writes nothing to any vault; the day in progress is never written; an existing file is never overwritten.
Prints each new file's path and sha256 (for cl-6.website and cl-6.security)."""
import sys,os,subprocess,time
data,out,key=sys.argv[1:4]
here=os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(here,'obs'))
import obs_lets as lets
today=time.strftime('%Y-%m-%d',time.gmtime())
days=sorted({d for d,_ in lets.all_hours(data)})
todo=[d for d in days if d<today and not os.path.exists(f'{out}/{d}.json')]
print('days in the data vault:',len(days),'| completed days without a file:',todo or 'none')
for d in todo:
    subprocess.run([sys.executable,'-I',os.path.join(here,'obs_daily.py'),'--from-data',data,'-',d,out,key],check=True)
