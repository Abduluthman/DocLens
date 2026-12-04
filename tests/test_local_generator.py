import json
import pytest
from doclens.rag.generation.client import OllamaClient
from doclens.rag.generation.context import build_messages
from doclens.rag.generation.errors import InvalidModelOutput, ResourceNotReady, RuntimeUnavailable
from doclens.rag.generation.transport import LocalHTTP, NoRedirect


def config():
    return {"base_url":"http://127.0.0.1:11434","timeout_seconds":180,"model":"qwen3:1.7b",
            "installed_runtime_version":"test","installed_model_digest":"digest",
            "memory_readiness_target_available_gib":4,"keep_alive":0,
            "options":{"num_ctx":4096,"num_predict":384,"num_gpu":0}}


class Transport:
    def __init__(self):
        self.calls=[]
        self.result={"done":True,"done_reason":"stop","prompt_eval_count":30,"eval_count":20,
                     "response":json.dumps({"status":"answered","answer":"text","citation_ids":["S1"]})}
    def request(self,path,payload=None):
        self.calls.append((path,payload))
        if path=="/api/version": return {"version":"test"}
        if path=="/api/tags": return {"models":[{"name":"qwen3:1.7b","digest":"digest"}]}
        return self.result


def inputs():
    return build_messages("factory?",[{"id":"S1","text":"evidence","headings":[],"release":"x"}])


def test_real_request_shape_without_model_loading():
    transport=Transport();client=OllamaClient(config(),transport,memory_probe=lambda:8)
    messages,schema=inputs()
    assert json.loads(client.generate(messages=messages,schema=schema))["status"]=="answered"
    payload=transport.calls[-1][1]
    assert payload["raw"] is True and payload["think"] is False and payload["stream"] is False
    assert payload["keep_alive"]==0 and payload["options"]["num_gpu"]==0
    assert client.last_metrics["eval_count"]==20


def test_low_memory_never_requests_inference():
    transport=Transport();client=OllamaClient(config(),transport,memory_probe=lambda:1.5)
    messages,schema=inputs()
    with pytest.raises(ResourceNotReady): client.generate(messages=messages,schema=schema)
    assert all(path!="/api/generate" for path,_ in transport.calls)


@pytest.mark.parametrize("field,value", [("done",False),("done_reason","length"),("prompt_eval_count",999999),
                                          ("eval_count",99999),("response",""),("thinking","unexpected trace")])
def test_incomplete_or_inconsistent_outputs_are_errors(field,value):
    transport=Transport();transport.result[field]=value
    client=OllamaClient(config(),transport,memory_probe=lambda:8)
    messages,schema=inputs()
    with pytest.raises(InvalidModelOutput): client.generate(messages=messages,schema=schema)


@pytest.mark.parametrize("field,value", [("installed_runtime_version","changed"),("installed_model_digest","changed"),
                                          ("installed_model_digest",None)])
def test_recorded_identity_required(field,value):
    c=config();c[field]=value
    transport=Transport();client=OllamaClient(c,transport,memory_probe=lambda:8)
    messages,schema=inputs()
    with pytest.raises(RuntimeUnavailable): client.generate(messages=messages,schema=schema)
    assert all(path!="/api/generate" for path,_ in transport.calls)


@pytest.mark.parametrize("url", ["https://example.org","http://example.org","http://user@localhost:11434", "http://localhost:11434/path", "http://127.0.0.1:bad", "http://127.0.0.1"])
def test_nonlocal_or_ambiguous_origins_rejected(url):
    with pytest.raises(ValueError): LocalHTTP(url)


def test_redirects_not_followed():
    with pytest.raises(RuntimeUnavailable): NoRedirect().redirect_request()


class Response:
    def __init__(self, data): self.data=data
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, count): return self.data[:count]


class Opener:
    def __init__(self, data=None, error=None): self.data,self.error=data,error
    def open(self, request, timeout):
        if self.error: raise self.error
        return Response(self.data)


def test_transport_json_and_size_checks():
    http=LocalHTTP("http://127.0.0.1:11434")
    http.opener=Opener(b'{"version":"test"}')
    assert http.request("/api/version")=={"version":"test"}
    for data in [b"bad json",b"[]",b"a"*262145]:
        http.opener=Opener(data)
        with pytest.raises(InvalidModelOutput): http.request("/api/version")


def test_transport_timeout_and_unavailable_are_distinct():
    from urllib.error import URLError, HTTPError
    from doclens.rag.generation.errors import GenerationTimeout
    http=LocalHTTP("http://127.0.0.1:11434")
    http.opener=Opener(error=URLError(TimeoutError()))
    with pytest.raises(GenerationTimeout): http.request("/api/version")
    http.opener=Opener(error=HTTPError("http://127.0.0.1",503,"unavailable",{},None))
    with pytest.raises(RuntimeUnavailable): http.request("/api/version")
