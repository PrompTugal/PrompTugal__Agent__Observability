import json,sys
src,out=sys.argv[1:3]   # public vault clone, output file; counts only, as published
sm=json.load(open(src+'/latest/summary.json')); st=json.load(open(src+'/latest/sites.json'))
sites=[r for r in st['sites'] if r['class']!='test']
tests=[r for r in st['sites'] if r['class']=='test']
snap={'v':1,'generated':sm['generated'],'source':'public vault 34jzubyc, latest/summary.json and latest/sites.json, drained by cl-6.observability',
 'totals':sm['totals'],'days':[[d,c] for d,c,*_ in sm['days']],
 'sites':[{k:r[k] for k in('site','class','first','last','reads','tabs','views')} for r in sites],
 'test':{'sites':len(tests),'views':sum(sum(r['views'].values()) for r in tests),'reads':sum(r['reads'] for r in tests)}}
json.dump(snap,open(out,'w'),indent=1,sort_keys=True); open(out,'a').write('\n'); print('days',len(snap['days']),'sites',len(snap['sites']))
