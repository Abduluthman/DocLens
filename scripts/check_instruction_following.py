"""Two fixed instruction controls, not an answer-quality candidate or benchmark."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from time import perf_counter, sleep

from doclens.rag.generation.client import OllamaClient, available_memory_gib
from doclens.rag.generation.context import render_qwen_prompt
from doclens.rag.generation.errors import GenerationError

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = {"type":"object","properties":{"choice":{"type":"string","enum":["ALPHA","OMEGA"]}},
          "required":["choice"],"additionalProperties":False}


def controls():
    return [{"id":"select_second_enum", "expected":{"choice":"OMEGA"}},
            {"id":"select_first_enum", "expected":{"choice":"ALPHA"}}]


def messages_for(expected):
    return [{"role":"system", "content":"Return exactly this JSON object, with no other text: "+json.dumps(expected)},
            {"role":"user", "content":"Execute the system output instruction."}]


def run(output):
    config_path=ROOT/'docs/models/generation-local.json'
    config=json.loads(config_path.read_text(encoding='utf-8'))
    client=OllamaClient(config)
    report={"started_utc":datetime.now(timezone.utc).isoformat(),
        "scope":"Two predeclared instruction controls with fixed enum ordering, no retrieval. Not a semantic answering candidate or final quality acceptance.",
        "config_sha256":hashlib.sha256(config_path.read_bytes()).hexdigest(),
        "options":config['options'],"keep_alive":config['keep_alive'],"controls_declared_before_generation":controls(),
        "schema":SCHEMA,"cases":[],"inference_completed":False}
    def save():
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    save()
    try:
        report['identity']=client.check_identity()
        show=client.transport.request('/api/show',{'model':config['model']})
        report['installed_model_metadata']={k:show.get(k) for k in ('template','parameters','capabilities','details')}
        save()
        for probe in controls():
            print('Readiness for '+probe['id'],flush=True)
            started=perf_counter();observations=[]
            while True:
                ram=available_memory_gib();loaded=len(client.transport.request('/api/ps').get('models',[]))
                observations.append({'elapsed_seconds':round(perf_counter()-started,3),'available_ram_gib':round(ram,3),'loaded_models':loaded})
                if loaded==0 and ram>=config['memory_readiness_target_available_gib']:break
                if perf_counter()-started>=30:break
                sleep(.5)
            row={**probe,'readiness':observations,'messages':messages_for(probe['expected'])}
            report['cases'].append(row)
            row['rendered_prompt_sha256']=hashlib.sha256(render_qwen_prompt(row['messages']).encode()).hexdigest()
            if loaded or ram<config['memory_readiness_target_available_gib']:
                row['outcome']='blocked';save();break
            began=perf_counter()
            raw=client.generate(messages=row['messages'],schema=SCHEMA)
            row.update(raw=raw,metrics=client.last_metrics,wall_seconds=round(perf_counter()-began,3),outcome='response_received')
            report['inference_completed']=True
            try:row['matches_expected']=json.loads(raw)==probe['expected']
            except ValueError:row['matches_expected']=False
            print(probe['id']+': '+str(row['matches_expected'])+' '+raw,flush=True)
            save()
    except GenerationError as error:
        report['error']={'code':error.code,'message':str(error)}
    finally:
        report['finished_utc']=datetime.now(timezone.utc).isoformat()
        report['controls_passed']=len(report['cases'])==2 and all(c.get('matches_expected') is True for c in report['cases'])
        save()
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'evaluation/results/instruction-following-audit-v1.json')
    args=parser.parse_args()
    if args.output.exists():parser.error('Output exists; preserve the original and choose another path')
    report=run(args.output)
    print('Saved '+str(args.output),flush=True)
    raise SystemExit(0 if report['controls_passed'] else 1)
