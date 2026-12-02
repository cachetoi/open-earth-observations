#!/usr/bin/env python3
"""Publish only reviewed count aggregates, never raw measurements. No network calls."""
import argparse, calendar, csv, datetime as dt, hashlib, json, pathlib, re, tempfile
from urllib.parse import urlsplit,parse_qs
ROOT=pathlib.Path(__file__).resolve().parents[1];FIELDS=['CountryCode','DatasetID','MeasuredFrom','MeasuredThrough','RecordCount','Status','Error','RetrievedAtUTC','SourceURL']

def validate_rows(path):
 ids={x['id'] for x in json.loads((ROOT/'public/data/dataset-catalog.json').read_text())};seen=set();out=[]
 with path.open(newline='',encoding='utf-8-sig') as f:
  reader=csv.DictReader(f)
  if reader.fieldnames!=FIELDS:raise ValueError('Unexpected CSV schema. Only approved aggregate columns can be published.')
  for r in reader:
   c,p,a,b=r['CountryCode'],r['DatasetID'],r['MeasuredFrom'],r['MeasuredThrough'];start,end=dt.date.fromisoformat(a),dt.date.fromisoformat(b)
   if not re.fullmatch('[A-Z]{3}',c) or p not in ids or start.day!=1 or end!=dt.date(start.year,start.month,calendar.monthrange(start.year,start.month)[1]) or start<dt.date(1995,1,1) or end>=dt.datetime.now(dt.timezone.utc).date():raise ValueError('Invalid country, protocol, or calendar month.')
   if r['Status']!='count returned' or r['Error'] or not re.fullmatch(r'\d+',r['RecordCount']) or int(r['RecordCount'])>2**53-1:raise ValueError('Incomplete or invalid record count. Review the retrieval report first.')
   stamp=dt.datetime.fromisoformat(r['RetrievedAtUTC']);
   if stamp.tzinfo is None:raise ValueError('Retrieval timestamp must contain a timezone.')
   u=urlsplit(r['SourceURL']);query=parse_qs(u.query)
   expected={'countrycode':[c],'protocols':[p],'startdate':[a],'enddate':[b],'geojson':['FALSE'],'sample':['TRUE']}
   if u.scheme!='https' or u.netloc!='api.globe.gov' or u.path!='/search/v1/measurement/protocol/measureddate/country/' or query!=expected or u.fragment:raise ValueError('Source URL does not match count request.')
   key=(c,p,a,b)
   if key in seen:raise ValueError('Duplicate month/country/dataset key.')
   seen.add(key);out.append(r)
 if not out:raise ValueError('No aggregate rows to publish.')
 return out

def publish(review_dir,dest,approved=False):
 if not approved:raise ValueError('Use --approve-reviewed only after data, source rights and scope have been reviewed.')
 path=review_dir/'monthly_counts.csv';m=json.loads((review_dir/'refresh_manifest.json').read_text());digest=hashlib.sha256(path.read_bytes()).hexdigest()
 if m.get('sha256')!=digest or m.get('completeForRequestedScope') is not True or m.get('measurementRowsStored') is not False:raise ValueError('Manifest/hash or coverage check failed.')
 rows=validate_rows(path)
 if len(rows)!=m.get('expectedQueries') or len(rows)!=m.get('successfulQueries'):raise ValueError('Manifest query counts do not reconcile.')
 dest.mkdir(parents=True,exist_ok=True);target=dest/'monthly-counts.csv';manifest=dest/'monthly-manifest.json';old=[]
 if target.exists():
  previous=json.loads(manifest.read_text());
  if previous.get('sha256')!=hashlib.sha256(target.read_bytes()).hexdigest():raise ValueError('Existing public count file failed checksum validation.')
  old=validate_rows(target)
 def key(r):return tuple(r[k] for k in ('CountryCode','DatasetID','MeasuredFrom','MeasuredThrough'))
 combined={key(r):r for r in old}
 for r in rows:
  k=key(r);current=combined.get(k)
  if not current or dt.datetime.fromisoformat(r['RetrievedAtUTC'])>=dt.datetime.fromisoformat(current['RetrievedAtUTC']):combined[k]=r
 merged=sorted(combined.values(),key=lambda r:(r['MeasuredFrom'],r['CountryCode'],r['DatasetID']))
 with tempfile.TemporaryDirectory(dir=dest) as tmp:
  f=pathlib.Path(tmp)/'monthly-counts.csv';j=pathlib.Path(tmp)/'monthly-manifest.json'
  with f.open('w',encoding='utf-8',newline='') as fh:w=csv.DictWriter(fh,fieldnames=FIELDS);w.writeheader();w.writerows(merged)
  info={'published':True,'globalCoverage':False,'source':'https://www.globe.gov/globe-data/globe-api','scope':'Reviewed sampled count pilot; selected country/dataset/month combinations only. Not a global census.','version':dt.datetime.now(dt.timezone.utc).isoformat(),'rows':len(merged),'countries':len({r['CountryCode'] for r in merged}),'datasets':len({r['DatasetID'] for r in merged}),'measuredFrom':min(r['MeasuredFrom'] for r in merged),'measuredThrough':max(r['MeasuredThrough'] for r in merged),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'notes':['Absence of a combination is not evidence of zero activity.','Same keys are replaced only by newer results. Do not sum this table with the overlapping fixed baseline.','Count-only sampled API endpoint; reviewed scope, not complete raw records.']}
  j.write_text(json.dumps(info,indent=2),encoding='utf-8');f.replace(target);j.replace(manifest)
 return info
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('review_dir',type=pathlib.Path);p.add_argument('--approve-reviewed',action='store_true');a=p.parse_args()
 try:print(json.dumps(publish(a.review_dir,ROOT/'public/data',a.approve_reviewed),indent=2))
 except (ValueError,OSError,KeyError,TypeError) as e:p.exit(2,str(e)+'\n')
