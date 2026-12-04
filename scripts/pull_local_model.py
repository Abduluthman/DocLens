"""Download the selected local model without requesting inference."""
import json
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener
from doclens.rag.generation.client import available_memory_gib
from doclens.rag.generation.transport import LocalHTTP

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    path = ROOT / "docs/models/generation-local.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    http = LocalHTTP(config["base_url"])
    runtime_version = http.request("/api/version")["version"]
    payload = json.dumps({"model":config["model"],"stream":True}).encode()
    request = Request(config["base_url"] + "/api/pull",data=payload,headers={"Content-Type":"application/json"})
    last_bucket = -1
    with build_opener(ProxyHandler({})).open(request,timeout=180) as response:
        for line in response:
            event=json.loads(line)
            if "error" in event:
                raise RuntimeError(event["error"])
            if event.get("total"):
                bucket=int(100*event.get("completed",0)/event["total"])//10
                if bucket!=last_bucket:
                    print(f"{event['status']}: {bucket*10}%",flush=True)
                    last_bucket=bucket
            else:
                print(event.get("status",""),flush=True)
    info=http.request("/api/show",{"model":config["model"]})
    if info.get("details",{}).get("family")!="qwen3":
        raise ValueError("Unexpected model family for the raw prompt adapter")
    model=next(m for m in http.request("/api/tags")["models"] if m["name"]==config["model"])
    config.update(installed_model_digest=model["digest"],installed_runtime_version=runtime_version,
                  installed_quantization=info["details"].get("quantization_level"),
                  runtime_capabilities=info.get("capabilities",[]),
                  status="installed_live_validation_pending")
    config["api_endpoint"]="/api/generate"
    config["prompt_adapter"]="qwen3-chatml-nonthinking-raw-v1"
    path.write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8")
    (ROOT/".models/ollama-model-info.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    available=available_memory_gib()
    loaded=http.request("/api/ps").get("models",[])
    setup={"runtime_version":runtime_version,"model":config["model"],"model_digest":model["digest"],
           "quantization":config["installed_quantization"],"loaded_models_after_download":len(loaded),
           "available_ram_gib":round(available,2),"target_available_gib":config["memory_readiness_target_available_gib"],
           "memory_ready":available>=config["memory_readiness_target_available_gib"],
           "inference_requested":False,"live_generation_verified":False,
           "scope":"Installation and metadata verification only; live generation acceptance remains pending"}
    (ROOT/"evaluation/results").mkdir(parents=True,exist_ok=True)
    (ROOT/"evaluation/results/local-model-installation.json").write_text(json.dumps(setup,indent=2)+"\n",encoding="utf-8")
    print("Model downloaded and identity recorded; inference was not requested")
    print("Digest:",model["digest"])
