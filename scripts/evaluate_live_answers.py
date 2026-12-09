"""Run predeclared acceptance questions through real Flask HTTP and local generation.

Named prompt profiles only; no service mock, model override, automatic retry, or memory-guard bypass.
Raw responses are saved after each attempt. Claim support requires separate review.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from threading import Thread
from time import perf_counter, sleep
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from werkzeug.serving import make_server
from doclens.web import create_app
from doclens.rag.generation.context import DEFAULT_PROMPT_PROFILE, PROMPT_PROFILES, prompt_profile_sha256
from doclens.rag.generation.client import OllamaClient, available_memory_gib
from doclens.rag.generation.extractive import selector_sha256
from doclens.rag.generation.answerability import strategy_sha256
from doclens.rag.generation.service import ANSWER_MODES

ROOT=Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def wait_for_release(client, target, seconds=30):
    started=perf_counter()
    observations=[]
    while True:
        available=available_memory_gib()
        loaded=len(client.transport.request('/api/ps').get('models', []))
        observations.append({'elapsed_seconds':round(perf_counter()-started,2),'available_ram_gib':round(available,3),'loaded_models':loaded})
        if loaded==0 and available>=target:
            return available, observations
        if perf_counter()-started>=seconds:
            return available, observations
        sleep(.5)


def run(dataset_path, output_path, resume_from=None, *, prompt_profile=DEFAULT_PROMPT_PROFILE, answer_mode="generative"):
    if answer_mode != "generative" and prompt_profile != DEFAULT_PROMPT_PROFILE:
        raise ValueError("Extractive mode has a fixed selector; do not supply a generative profile")
    dataset=json.loads(dataset_path.read_text(encoding='utf-8'))
    config_path=ROOT/'docs/models/generation-local.json'
    config=json.loads(config_path.read_text(encoding='utf-8'))
    client=OllamaClient(config)
    model=client.check_identity()
    profile_hash=selector_sha256() if answer_mode == "extractive-v1" else prompt_profile_sha256(prompt_profile)
    profile_id="extractive-selector-v1" if answer_mode == "extractive-v1" else prompt_profile
    if answer_mode in ("answerability-v1","quote-gate-v1"):
        profile_hash=strategy_sha256(answer_mode)
        profile_id=answer_mode
    implementation_hashes={str(p):digest(ROOT/p) for p in (
        Path('src/doclens/rag/generation/context.py'), Path('src/doclens/rag/generation/contracts.py'),
        Path('src/doclens/rag/generation/service.py'), Path('src/doclens/rag/generation/client.py'),
        Path('src/doclens/rag/generation/extractive.py'), Path('src/doclens/web/__init__.py'),
        Path('src/doclens/rag/generation/answerability.py'))}
    previous=[]
    previous_mismatches=[]
    if resume_from is not None:
        prior=json.loads(resume_from.read_text(encoding='utf-8'))
        for key, expected in [('dataset_sha256',digest(dataset_path)),('config_sha256',digest(config_path)),('passages_sha256',digest(ROOT/'data/processed/flask-passages.jsonl')),('model_digest',model['digest'])]:
            if prior.get(key)!=expected: raise ValueError('Resume input changed: '+key)
        for key, expected in [('answer_mode',answer_mode),('prompt_profile',profile_id),('prompt_sha256',profile_hash),('implementation_sha256',implementation_hashes)]:
            if prior.get(key)!=expected: raise ValueError('Resume input changed or missing: '+key)
        received=[row for row in prior['cases'] if row.get('outcome')=='response_received']
        previous=list(dict.fromkeys(prior.get('previously_completed_case_ids',[])+[row['id'] for row in received]))
        previous_mismatches=prior.get('previous_status_mismatch_case_ids',[])+[row['id'] for row in received if not row['status_matches_expectation']]
    cases=[case for case in dataset['cases'] if case['id'] not in previous]
    report={'started_utc' :datetime.now(timezone.utc).isoformat(), 'scope':dataset['scope'],
            'answer_mode':answer_mode,'prompt_profile':profile_id,'prompt_sha256':profile_hash,'implementation_sha256':implementation_hashes,
            'previous_status_mismatch_case_ids':previous_mismatches,
            'dataset_sha256':digest(dataset_path),'config_sha256':digest(config_path),
            'passages_sha256':digest(ROOT/'data/processed/flask-passages.jsonl'),
            'runtime_version':config['installed_runtime_version'],'model':model['name'],'model_digest':model['digest'],
            'generation_options':config['options'],'keep_alive':config['keep_alive'],
            'inference_requested':False,'cases':[], 'previously_completed_case_ids':previous,
            'resume_from_sha256':digest(resume_from) if resume_from else None,'resume_from':str(resume_from) if resume_from else None}
    def save():
        output_path.parent.mkdir(parents=True,exist_ok=True)
        output_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    save()
    app=create_app({'DOCLENS_PROJECT_ROOT':str(ROOT),'DOCLENS_PROMPT_PROFILE':prompt_profile,'DOCLENS_ANSWER_MODE':answer_mode})
    server=make_server('127.0.0.1',0,app,threaded=True)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    opener=build_opener(ProxyHandler({}))
    try:
        for case in cases:
            print('Checking release/readiness for '+case['id']+' ...',flush=True)
            available,wait=wait_for_release(client,config['memory_readiness_target_available_gib'])
            row={'id':case['id'],'question':case['question'],'expected_status':case['expected_status'],
                 'available_ram_gib_before':round(available,3),'review_status':'pending','readiness_wait':wait}
            report['cases'].append(row)
            if available<config['memory_readiness_target_available_gib'] or wait[-1]['loaded_models']:
                row.update(outcome='blocked',error={'code':'insufficient_memory','message':'Memory/model-release preflight not met after bounded wait; no request made.'})
                print(case['id']+': BLOCKED before request',flush=True);save();break
            print('Running '+case['id']+' ...',flush=True)
            started=perf_counter()
            request=Request(f'http://127.0.0.1:{server.server_port}/api/ask',data=json.dumps({'question':case['question']}).encode('utf-8'),headers={'Content-Type':'application/json'})
            report['inference_requested']=True
            try:
                try: response=opener.open(request,timeout=config['timeout_seconds']+60)
                except HTTPError as error: response=error
                with response:
                    row['http_status']=response.status
                    row['response']=json.loads(response.read().decode('utf-8'))
                row['status_matches_expectation']=row['response'].get('status')==case['expected_status']
                row['outcome']='response_received' if row['response'].get('status')!='error' else 'operational_error'
            except Exception as error:
                row.update(outcome='transport_error',error={'type':type(error).__name__,'message':str(error)})
            row['wall_seconds']=round(perf_counter()-started,3)
            instance=app.extensions['doclens'].instance
            if instance is not None:
                row['context']=dict(instance.last_context_summary)
                row['runtime_metrics']=dict(instance.last_generation_metrics)
                if getattr(instance,'last_selection_output',None) is not None:
                    row['selection_output']=instance.last_selection_output
            row['available_ram_gib_after']=round(available_memory_gib(),3)
            print(case['id']+': '+str(row.get('http_status'))+' '+row['outcome']+' '+str(row['wall_seconds'])+'s',flush=True)
            save()
            if row['outcome'] in ('transport_error','operational_error'):
                # Inspect failures before spending more compute; do not retry or mask them.
                break
    finally:
        server.shutdown();server.server_close()
        report['finished_utc']=datetime.now(timezone.utc).isoformat()
        report['attempted_cases']=len(report['cases']);report['total_cases']=len(cases);report['total_dataset_cases']=len(dataset['cases'])
        report['skipped_cases']=len(cases)-len(report['cases'])
        report['claim_support_review']='pending; HTTP status/citation identity are not correctness'
        save()
    return report

def collection_exit_code(report):
    """Operational completion and expected statuses are separate from semantic review."""
    if report['skipped_cases'] or any(row['outcome']!='response_received' for row in report['cases']):
        return 1
    if report.get('previous_status_mismatch_case_ids') or any(not row['status_matches_expectation'] for row in report['cases']):
        return 2
    return 0


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=ROOT/'evaluation/datasets/generation-acceptance-v1.json')
    parser.add_argument('--output',type=Path,default=ROOT/'evaluation/results/generation-acceptance-v1-raw.json')
    parser.add_argument('--resume-from',type=Path,help='Skip received cases from a matching raw report; preserve the earlier report')
    parser.add_argument('--prompt-profile',choices=sorted(PROMPT_PROFILES),default=DEFAULT_PROMPT_PROFILE)
    parser.add_argument("--answer-mode",choices=ANSWER_MODES,default="generative")
    args=parser.parse_args()
    if args.output.exists():parser.error('Output exists; choose a new file to preserve previous runs')
    result=run(args.dataset,args.output,args.resume_from,prompt_profile=args.prompt_profile,answer_mode=args.answer_mode)
    print('Saved '+str(args.output),flush=True)
    received=[row for row in result['cases'] if row['outcome']=='response_received']
    matched=sum(row['status_matches_expectation'] for row in received)
    print(f"This run: {len(received)} responses; {matched} expected statuses matched; claim-support review still required.",flush=True)
    raise SystemExit(collection_exit_code(result))
