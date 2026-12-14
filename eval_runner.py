"""Run the authored evaluations against already running local APIs."""
import argparse, json, statistics, time, urllib.request
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parent; DATA=ROOT/'data'; EVAL=DATA/'evals'
URLS={'knowledge':'http://127.0.0.1:8001','inbox':'http://127.0.0.1:8002','scope':'http://127.0.0.1:8003'}
def get(url):
 with urllib.request.urlopen(url,timeout=10) as r:return json.loads(r.read())
def post(url,payload):
 req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=180) as r:return json.loads(r.read())
def timed_post(url,payload):
 start=time.perf_counter(); response=post(url,payload); return response,round((time.perf_counter()-start)*1000)
def cases(task,limit):
 if task=='knowledge':return json.loads((EVAL/'knowledge.json').read_text(encoding='utf8'))[:limit]
 if task=='scope':return json.loads((EVAL/'scope.json').read_text(encoding='utf8'))[:limit]
 emails=json.loads((DATA/'emails.json').read_text(encoding='utf8')); groups=defaultdict(list)
 for item in emails:groups[item['category']].append(item)
 selected=[]; categories=list(groups)
 while categories and len(selected)<limit:
  remaining=[]
  for category in categories:
   if groups[category]:selected.append(groups[category].pop(0))
   if groups[category]:remaining.append(category)
   if len(selected)>=limit:break
  categories=remaining
 return selected
def evaluate(task,item):
 if task=='knowledge':
  d,elapsed=timed_post(URLS[task]+'/query',{'question':item['question']}); source_ok=bool(d.get('sources')) if item['expected_status']=='answered' else True
  passed=d.get('status')==item['expected_status'] and source_ok and all(t.lower() in d.get('answer','').lower() for t in item['required_answer_terms'])
  return {'task':task,'case_id':item['id'],'expected':item['expected_status'],'actual':d.get('status'),'passed':passed,'latency_ms':elapsed,'model':d.get('model'),'usage':d.get('usage'),'cost_usd':d.get('cost_usd'),'sources':d.get('sources',[]),'failure_reason':None if passed else 'status, answer phrase, or citation criteria not met'}
 if task=='inbox':
  email=item.get('body') or item.get('email',''); d,elapsed=timed_post(URLS[task]+'/draft',{'email':email}); expected=item['category']; passed=d.get('category')==expected and bool(d.get('reply')) and d.get('status')=='pending_review'
  return {'task':task,'case_id':item['id'],'expected':expected,'actual':d.get('category'),'passed':passed,'latency_ms':elapsed,'model':d.get('models'),'usage':d.get('usage'),'cost_usd':d.get('cost_usd'),'failure_reason':None if passed else 'classification, draft, or human review criteria not met'}
 project_id=f"EVAL-{item['id']}-{int(time.time()*1000)}";d,elapsed=timed_post(URLS[task]+'/generate',{'transcript':item['transcript'],'project_id':project_id}); observed=' '.join(r.get('text','') for r in d.get('requirements',[])).lower(); terms_ok=all(t.lower() in observed for t in item['required_terms']); passed=terms_ok and d.get('approval',{}).get('status')=='pending' and bool(d.get('estimates'))
 return {'task':task,'case_id':item['id'],'expected_terms':item['required_terms'],'actual_requirements':[x.get('text') for x in d.get('requirements',[])],'passed':passed,'latency_ms':elapsed,'model':d.get('model'),'usage':d.get('usage'),'cost_usd':d.get('usage',{}).get('cost_usd'),'failure_reason':None if passed else 'requirement coverage, estimate, or approval criteria not met'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--task',choices=['knowledge','inbox','scope','all'],default='all');p.add_argument('--limit',type=int,default=20);args=p.parse_args()
 tasks=list(URLS) if args.task=='all' else [args.task]
 for task in tasks:
  health=get(URLS[task]+'/health')
  if not health.get('claude_configured'):raise SystemExit(f"{task}: Claude is not configured. Set ANTHROPIC_API_KEY in .env and restart start.py.")
 rows=[]; out=DATA/'eval-results.jsonl'
 for task in tasks:
  for item in cases(task,args.limit):
   try:row=evaluate(task,item)
   except Exception as error:row={'task':task,'case_id':item.get('id','unknown'),'passed':False,'failure_reason':str(error)}
   rows.append(row); out.parent.mkdir(exist_ok=True)
   with out.open('a',encoding='utf8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
  subset=[r for r in rows if r['task']==task]; lat=[r['latency_ms'] for r in subset if r.get('latency_ms') is not None]; known_cost=[r['cost_usd'] for r in subset if isinstance(r.get('cost_usd'),(int,float))]
  print(json.dumps({'task':task,'model':health.get('model'),'cases':len(subset),'passed':sum(bool(r.get('passed')) for r in subset),'median_latency_ms':statistics.median(lat) if lat else None,'p95_latency_ms':sorted(lat)[min(len(lat)-1,int(.95*len(lat)))] if lat else None,'cost_usd_total':round(sum(known_cost),8) if len(known_cost)==len(subset) and subset else None,'results_file':str(out)},ensure_ascii=False))
if __name__=='__main__':main()
