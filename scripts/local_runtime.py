"""Run setup/checks with the runtime in one process session, then stop that owned server."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import time
from doclens.rag.generation.errors import RuntimeUnavailable, GenerationTimeout
from doclens.rag.generation.transport import LocalHTTP

ROOT=Path(__file__).resolve().parents[1]
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["pull","check","smoke","ask"])
    parser.add_argument("question",nargs="?")
    args=parser.parse_args()
    config=json.loads((ROOT/"docs/models/generation-local.json").read_text(encoding="utf-8"))
    http=LocalHTTP(config["base_url"],timeout=2)
    try:
        version=http.request("/api/version")
    except (RuntimeUnavailable,GenerationTimeout):
        version=None
    if version is not None:
        raise SystemExit("A runtime already answers here. Use the ordinary CLI with that runtime or stop it deliberately; this command will not replace it.")
    helpers=runpy.run_path(str(ROOT/"scripts/serve_ollama.py"))
    exe=helpers["verified_executable"]()
    log=(ROOT/".models/runtime/session-server.log").open("ab")
    process=subprocess.Popen([str(exe),"serve"],cwd=exe.parent,env=helpers["runtime_environment"](),
                             stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        ready=False
        for _ in range(30):
            if process.poll() is not None:
                raise RuntimeError("Owned runtime exited; inspect .models/runtime/session-server.log")
            try:
                print("Runtime ready:",http.request("/api/version"),flush=True)
                ready=True
                break
            except (RuntimeUnavailable,GenerationTimeout):
                time.sleep(0.25)
        if not ready: raise RuntimeError("Runtime readiness was not confirmed")
        script={"pull":"pull_local_model.py","check":"check_local_generation.py","smoke":"smoke_local_generation.py","ask":"ask.py"}[args.action]
        sys.argv=[script]+([args.question] if args.question is not None else [])
        if args.action=="ask" and args.question is None: parser.error("ask requires a question")
        runpy.run_path(str(ROOT/"scripts"/script),run_name="__main__")
    finally:
        # This is the Popen handle created above, never an arbitrary PID from a file.
        process.terminate()
        try: process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)
        log.close()
