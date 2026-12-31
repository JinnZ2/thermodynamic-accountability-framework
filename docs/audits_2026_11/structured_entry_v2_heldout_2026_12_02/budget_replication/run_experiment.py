#!/usr/bin/env python3
"""Run once only AFTER this complete directory is committed and pushed. No scoring here."""
from pathlib import Path
import argparse,concurrent.futures,hashlib,json,subprocess,sys,threading,time
from datetime import datetime,timezone
import openai
from openai import OpenAI
Q=Path(__file__).resolve().parent
P=Q.parent
sys.path.insert(0,str(P/'frozen/v2'))
import score
MODEL='gpt-6-luna'
EFFORT='high'
WORKERS=6
CAP=2400
LOCK=threading.Lock()
def now():return datetime.now(timezone.utc).isoformat()
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def git(*args):return subprocess.check_output(['git',*args],cwd=P,text=True).strip()
def verify(prereg):
    root=Path(git('rev-parse','--show-toplevel'));rel=P.relative_to(root)
    manifest=json.loads((Q/'FROZEN_SHA256.json').read_text())
    for name,digest in manifest.items():
        assert hashlib.sha256((P/name).read_bytes()).hexdigest()==digest, name
        registered=subprocess.check_output(['git','show',f'{prereg}:{rel/name}'],cwd=root)
        assert hashlib.sha256(registered).hexdigest()==digest, name
    assert git('rev-parse','HEAD')==prereg,'Start only from the registration commit'
    branch=git('branch','--show-current')
    remote=git('ls-remote','origin','refs/heads/'+branch).split()[0]
    assert remote==prereg,'Registration must already be pushed'
    assert not (Q/'run').exists(),'No repeated run or overwrite'
    return root,branch,manifest

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prereg',required=True);a=ap.parse_args()
    root,branch,manifest=verify(a.prereg)
    out=Q/'run';out.mkdir();(out/'raw').mkdir()
    items=json.loads((P/'items.json').read_text())['items']
    outputs={x['id']:{'U':[None]*3,'S':[None]*3} for x in items}
    started=now()
    dump(out/'RUN_STARTED.json',{'started_utc':started,'prereg_commit':a.prereg,'remote_branch_verified':branch,'frozen_manifest_sha256':hashlib.sha256((Q/'FROZEN_SHA256.json').read_bytes()).hexdigest(),'model_requested':MODEL,'reasoning_effort':EFFORT,'max_completion_tokens':CAP,'workers':WORKERS,'sdk':'openai '+openai.__version__,'python':sys.version,'cache':'No client cache; provider-side caching not exposed/controlled','calls_planned':180})
    jobs=[]
    for r in range(3):
        for it in items:
            for arm in (('U','S') if r%2==0 else ('S','U')):
                jobs.append((len(jobs),it,arm,r))
    dump(out/'call_plan.json',[{'order':i,'id':it['id'],'arm':arm,'run':r+1} for i,it,arm,r in jobs])
    client=OpenAI(max_retries=0,timeout=240.0)
    def call(job):
        i,it,arm,r=job
        prompt=(score.PROMPT_U if arm=='U' else score.PROMPT_S).format(m=it['measurand'])
        source=(P/'sources'/f"{it['source_key']}.txt").read_text()
        message=prompt+'\n\nSOURCE TEXT:\n'+source
        rec={'order':i,'id':it['id'],'arm':arm,'run':r+1,'request_sha256':hashlib.sha256(message.encode()).hexdigest(),'attempts':[]}
        text=None
        for attempt in range(2):
            ev={'attempt':attempt+1,'started_utc':now()}
            try:
                resp=client.chat.completions.create(model=MODEL,messages=[{'role':'user','content':message}],max_completion_tokens=CAP,extra_body={'reasoning':{'effort':EFFORT}})
                data=resp.model_dump(mode='json');ev['ended_utc']=now()
                dump(out/'raw'/f'{i:03d}_attempt{attempt+1}.json',data)
                choices=getattr(resp,'choices',None)
                if not choices:raise RuntimeError('Response has no choices')
                text=choices[0].message.content
                if text is not None and not isinstance(text,str):raise RuntimeError('Non-string reader output')
                ev.update({'response_id':resp.id,'returned_model':resp.model,'finish_reason':choices[0].finish_reason,'usage':data.get('usage'),'empty':not bool(text)})
                rec['attempts'].append(ev);break
            except Exception as exc:
                ev['ended_utc']=now();ev['error_type']=type(exc).__name__;ev['error']=str(exc)[:1800]
                rec['attempts'].append(ev)
                status=getattr(exc,'status_code',None)
                transient=isinstance(exc,(openai.APIConnectionError,openai.APITimeoutError)) or status in (408,409,429) or (isinstance(status,int) and status>=500)
                # A provider/model/credit failure is not silently repaired or switched.
                if not transient or attempt==1:break
                time.sleep(2)
        rec['completed_utc']=now();rec['has_output']=bool(text)
        with LOCK:
            outputs[it['id']][arm][r]=text
            dump(out/'outputs.json',outputs)
            with (out/'calls.jsonl').open('a') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
            done=sum(v is not None for arms in outputs.values() for vs in arms.values() for v in vs)
            if (i+1)%6==0:print(f'Finished slot {i+1}/180; non-null outputs {done}',flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        records=list(pool.map(call,jobs))
    dump(out/'RUN_COMPLETED.json',{'started_utc':started,'completed_utc':now(),'prereg_commit':a.prereg,'completed_slots':len(records),'nonempty_outputs':sum(x['has_output'] for x in records),'attempt_count':sum(len(x['attempts']) for x in records),'failed_or_empty_slots':[{'id':x['id'],'arm':x['arm'],'run':x['run']} for x in records if not x['has_output']]})
    print('Reader run complete. Frozen scorer must be invoked separately.',flush=True)
if __name__=='__main__':main()
