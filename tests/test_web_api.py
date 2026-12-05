import json
from threading import Event
from concurrent.futures import ThreadPoolExecutor
import pytest
from doclens.web import create_app
from doclens.rag.generation.errors import ContextBudgetError, GenerationTimeout, InvalidModelOutput, ResourceNotReady, RuntimeUnavailable
from doclens.rag.generation.service import AnswerService
from doclens.rag.retrieval.keyword import KeywordIndex


def response(status="answered"):
    return {"status":status,"answer":"A test answer" if status=="answered" else None,
            "citations":[],"evidence":[],"error":None}


class Service:
    def __init__(self, result=None, error=None):
        self.calls=[];self.result=result if result is not None else response();self.error=error
    def ask(self, question):
        self.calls.append(question)
        if self.error: raise self.error
        return self.result


def test_answer_and_insufficient_evidence_are_business_successes():
    for status in ("answered","insufficient_evidence"):
        service=Service(response(status))
        client=create_app({"TESTING":True},answer_service=service).test_client()
        result=client.post("/api/ask",json={"question":"  factory?  "})
        assert result.status_code==200
        assert result.json["status"]==status
        assert service.calls==["factory?"]


@pytest.mark.parametrize("payload", [None,[],"question",{}, {"question":""},{"question":" "},
                                     {"question":False},{"question":5},{"question":"a"*1001},
                                     {"question":"q","model":"other"}])
def test_bad_payloads_never_reach_service(payload):
    service=Service();client=create_app({"TESTING":True},answer_service=service).test_client()
    result=client.post("/api/ask",data=json.dumps(payload),content_type="application/json")
    assert result.status_code==400 and result.json["status"]=="error"
    assert not service.calls


def test_malformed_json_content_type_and_request_size():
    service=Service();client=create_app({"TESTING":True},answer_service=service).test_client()
    assert client.post("/api/ask",data="bad",content_type="text/plain").status_code==415
    result=client.post("/api/ask",data="{",content_type="application/json")
    assert result.status_code==400 and result.json["error"]["code"]=="invalid_json"
    result=client.post("/api/ask",data='{"question":"'+"a"*17000+'"}',content_type="application/json")
    assert result.status_code==413 and result.json["status"]=="error"
    assert not service.calls


@pytest.mark.parametrize("error,code,status", [
    (ResourceNotReady("Free RAM"),"insufficient_memory",503),
    (RuntimeUnavailable("Start Ollama"),"runtime_unavailable",503),
    (GenerationTimeout("Timed out"),"generation_timeout",504),
    (InvalidModelOutput("Invalid output"),"invalid_model_output",502),
    (ContextBudgetError("Too much context"),"context_budget_exceeded",413),
])
def test_operational_failures_stay_distinct(error,code,status):
    service=Service(error=error)
    client=create_app({"TESTING":True},answer_service=service).test_client()
    result=client.post("/api/ask",json={"question":"factory?"})
    assert result.status_code==status
    assert result.json["status"]=="error" and result.json["answer"] is None
    assert result.json["error"]["code"]==code


def test_health_is_lazy_and_factory_is_reused():
    builds=[];service=Service()
    def factory(): builds.append(True);return service
    app=create_app({"TESTING":True},service_factory=factory);client=app.test_client()
    assert client.get("/health").status_code==200 and builds==[]
    assert client.post("/api/ask",json={"question":"one"}).status_code==200
    assert client.post("/api/ask",json={"question":"two"}).status_code==200
    assert builds==[True]


def test_missing_assets_are_unavailable_not_invalid_question():
    def factory(): raise FileNotFoundError("private absolute path")
    client=create_app({"TESTING":True},service_factory=factory).test_client()
    result=client.post("/api/ask",json={"question":"q"})
    assert result.status_code==503 and result.json["error"]["code"]=="runtime_unavailable"
    assert "private absolute path" not in result.get_data(as_text=True)


def test_unexpected_failure_is_generic_and_does_not_keep_lock():
    service=Service(error=RuntimeError("internal detail"))
    client=create_app({"TESTING":True},answer_service=service).test_client()
    result=client.post("/api/ask",json={"question":"q"})
    assert result.status_code==500 and "internal detail" not in result.get_data(as_text=True)
    service.error=None
    assert client.post("/api/ask",json={"question":"q"}).status_code==200


def test_concurrent_question_is_busy_without_second_service_call():
    entered,release=Event(),Event()
    class Blocking(Service):
        def ask(self, question):
            self.calls.append(question);entered.set()
            assert release.wait(3)
            return response()
    service=Blocking();app=create_app({"TESTING":True},answer_service=service)
    def first_request():
        with app.test_client() as client: return client.post("/api/ask",json={"question":"first"}).status_code
    with ThreadPoolExecutor(max_workers=1) as pool:
        future=pool.submit(first_request)
        try:
            assert entered.wait(3)
            result=app.test_client().post("/api/ask",json={"question":"second"})
            assert result.status_code==503 and result.json["error"]["code"]=="service_busy"
        finally: release.set()
        assert future.result(timeout=3)==200
    assert service.calls==["first"]


def test_real_retrieval_context_and_citation_mapping_with_controlled_generator():
    passage={"id":"p1","headings":["Factory"],"text":"A factory creates configured application instances.",
             "release":"3.1.2","source_url":"https://example.org/p1"}
    class Generator:
        def generate(self,**kwargs):
            assert "configured application instances" in kwargs["messages"][1]["content"]
            return '{"status":"answered","answer":"A factory creates configured app instances.","citation_ids":["S1"]}'
    service=AnswerService(KeywordIndex([passage]),Generator())
    client=create_app({"TESTING":True},answer_service=service).test_client()
    result=client.post("/api/ask",json={"question":"factory?"})
    assert result.status_code==200
    assert result.json["citations"]==[{"id":"S1","passage_id":"p1","source_url":"https://example.org/p1"}]
    assert result.json["evidence"][0]["text"]==passage["text"]


def test_api_routing_errors_use_json():
    client=create_app({"TESTING":True},answer_service=Service()).test_client()
    assert client.get("/api/ask").status_code==405
    assert "POST" in client.get("/api/ask").headers["Allow"]
    assert client.get("/api/ask").json["status"]=="error"
    assert client.get("/api/missing").status_code==404
    assert client.get("/api/missing").json["status"]=="error"
