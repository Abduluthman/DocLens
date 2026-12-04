"""Check runtime/model/memory readiness without requesting inference."""
import json
from pathlib import Path
from doclens.rag.generation.client import OllamaClient, available_memory_gib
from doclens.rag.generation.errors import GenerationError

ROOT=Path(__file__).resolve().parents[1]
if __name__=="__main__":
    config=json.loads((ROOT/"docs/models/generation-local.json").read_text(encoding="utf-8"))
    available=available_memory_gib()
    result={"available_ram_gib":round(available,2),"target_available_gib":config["memory_readiness_target_available_gib"],
            "memory_ready":available>=config["memory_readiness_target_available_gib"],"identity_ready":False}
    try:
        client=OllamaClient(config)
        model=client.check_identity()
        result["identity_ready"]=True
        result["runtime_version"]=config["installed_runtime_version"]
        result["model"]=config["model"]
        result["model_digest"]=model["digest"]
        result["quantization"]=config.get("installed_quantization")
        result["loaded_models"]=len(client.transport.request("/api/ps").get("models",[]))
    except GenerationError as error:
        result["identity_error"]={"code":error.code,"message":str(error)}
    result["ready_for_live_checks"]=result["memory_ready"] and result["identity_ready"]
    result["inference_requested"]=False
    result["live_generation_verified"]=False
    output=ROOT/"evaluation/results/local-generation-readiness.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["ready_for_live_checks"] else 1)
