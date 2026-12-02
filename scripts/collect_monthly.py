#!/usr/bin/env python3
"""Opt-in bounded public count pilot; never publishes or retains individual observations.
Run after approval: python scripts/collect_monthly.py --config refresh-config.json
Default is dry run; add --execute to call the public source. Output is for review.
"""
import argparse, calendar, csv, datetime as dt, hashlib, itertools, json, pathlib, re, sys, time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
ROOT=pathlib.Path(__file__).resolve().parents[1]
URL='https://api.globe.gov/search/v1/measurement/protocol/measureddate/country/'
MAX_QUERIES=48; MAX_BYTES=3_000_000

def read_config(path):
 cfg=json.loads(path.read_text(encoding='utf-8'))
 valid={x['id'] for x in json.loads((ROOT/'public/data/dataset-catalog.json').read_text(encoding='utf-8'))}
 countries=cfg.get('countries',[]); ids=cfg.get('datasets',[]); months=cfg.get('months',[])
 if not all(isinstance(x,list) and x for x in [countries,ids,months]): raise ValueError('Choose nonempty countries, datasets and months lists.')
 if any(len(x)!=len(set(x)) for x in [countries,ids,months]): raise ValueError('Duplicate configuration entries.')
 if any(not isinstance(c,str) or not re.fullmatch('[A-Z]{3}',c) for c in countries): raise ValueError('Use uppercase ISO3 contributor codes.')
 if any(p not in valid for p in ids): raise ValueError('Unknown dataset ID; compare against the bundled API catalog.')
 if months==['previous-complete-month']:
  today=dt.datetime.now(dt.timezone.utc).date();months=[(today.replace(day=1)-dt.timedelta(days=1)).strftime('%Y-%m')]
 if len(countries)*len(ids)*len(months)>MAX_QUERIES: raise ValueError(f'Pilot cap is {MAX_QUERIES} queries per run; narrow the configuration.')
 jobs=[]
 for month in months:
  if not isinstance(month,str) or not re.fullmatch(r'\d{4}-\d{2}',month): raise ValueError('Months must be YYYY-MM.')
  y,m=map(int,month.split('-'));a=dt.date(y,m,1);b=dt.date(y,m,calendar.monthrange(y,m)[1]);now=dt.datetime.now(dt.timezone.utc).date()
  if a<dt.date(1995,1,1) or b>=now: raise ValueError('Choose completed calendar months from 1995 onward.')
  for c,p in itertools.product(countries,ids):
   query=dict(countrycode=c,protocols=p,startdate=a.isoformat(),enddate=b.isoformat(),geojson='FALSE',sample='TRUE')
   jobs.append(dict(CountryCode=c,DatasetID=p,MeasuredFrom=a.isoformat(),MeasuredThrough=b.isoformat(),SourceURL=URL+'?'+urlencode(query)))
 return jobs

def get_count(url):
 # Count only, never save the sampled measurement payload. Stop on rate limiting.
 req=Request(url,headers={'Accept':'application/json','User-Agent':'OpenEarthObservations/0.3 (bounded public count pilot)'})
 with urlopen(req,timeout=30) as response:
  if response.geturl()!=url: raise ValueError('Unexpected redirect.')
  raw=response.read(MAX_BYTES+1)
 if len(raw)>MAX_BYTES: raise ValueError('Response exceeds pilot limit.')
 obj=json.loads(raw);n=obj.get('count');rows=obj.get('results')
 if type(n)!=int or n<0 or not isinstance(rows,list) or len(rows)>n: raise ValueError('Unexpected count response.')
 return n

def run(jobs,out,execute=False,fetch=get_count,pause=time.sleep):
 if not execute:
  print(json.dumps({'dryRun':True,'queries':jobs,'maximumQueries':MAX_QUERIES},indent=2));return None
 # Unique versioned snapshot, no automatic merging with other months or earlier baseline.
 stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=out/stamp;out.mkdir(parents=True,exist_ok=False)
 rows=[];stop=False
 for j in jobs:
  now=dt.datetime.now(dt.timezone.utc).isoformat();r={**j,'RetrievedAtUTC':now,'RecordCount':None,'Status':'not attempted','Error':''}
  if not stop:
   try:r['RecordCount']=fetch(j['SourceURL']);r['Status']='count returned'
   except HTTPError as exc:
    r['Status']='failed';r['Error']=f'HTTP {exc.code}';stop=exc.code in (401,403,429,503)
   except (URLError,TimeoutError,ValueError,OSError,TypeError) as exc:r['Status']='failed';r['Error']=str(exc)[:300]
   if not stop:pause(1)
  else:r['Error']='Stopped following upstream restriction or rate limit.'
  rows.append(r);print(r['CountryCode'],r['DatasetID'],r['MeasuredFrom'],r['Status'],flush=True)
 path=out/'monthly_counts.csv';fields=['CountryCode','DatasetID','MeasuredFrom','MeasuredThrough','RecordCount','Status','Error','RetrievedAtUTC','SourceURL']
 with path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 succeeded=sum(r['Status']=='count returned' for r in rows)
 manifest={'version':stamp,'kind':'bounded monthly contributor-affiliation count pilot','source':URL,'expectedQueries':len(jobs),'successfulQueries':succeeded,'completeForRequestedScope':succeeded==len(jobs),'globalCoverage':False,'published':False,'measurementRowsStored':False,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'notes':['Counts returned by the sampled query endpoint. Validate against official full results or the earlier reconciled baseline before production use.','Blank count means failed or unattempted query, not zero. Explicit zero means the API returned zero.','Reconcile earlier months for delayed uploads. Do not append overlapping time windows.','These are only the selected country and dataset combinations, not a global census.']}
 (out/'refresh_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print('Review output:',out);return manifest

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--config',type=pathlib.Path,default=ROOT/'refresh-config.json');ap.add_argument('--execute',action='store_true');ap.add_argument('--out',type=pathlib.Path,default=ROOT/'refresh-output');args=ap.parse_args()
 try:
  manifest=run(read_config(args.config),args.out,args.execute)
  if manifest and not manifest['completeForRequestedScope']:sys.exit(2)
 except (ValueError,OSError,KeyError,TypeError) as e:sys.exit(str(e))
