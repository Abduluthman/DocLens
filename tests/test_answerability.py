"""Sufficiency strategy mechanics, without semantic claims or model inference."""
import json
import pytest
from doclens.rag.generation.answerability import reasoned_selection, gated_selection, strategy_options
from doclens.rag.generation.extractive import ExtractiveAnswerService
from doclens.rag.generation.errors import InvalidModelOutput
from doclens.rag.generation.service import load_answer_service


class Retriever:
    def search(self,q,top_k):
        return [{"passage":{"id":f"p{i}","text":text,"headings":["Docs"],"release":"3.1.2", "source_url":f"https://example.org/{i}"}}
                for i,text in enumerate(["Exact first source.","Exact second source."])]


class Client:
    def __init__(self,payload):self.payload=payload;self.calls=[]
    def generate(self,**kwargs):self.calls.append(kwargs);return json.dumps(self.payload)


@pytest.mark.parametrize("mode,payload",[
    ("answerability-v1",{"reason":"The excerpt states the requested fact.","decision":"supported","quote_id":"Q1"}),
    ("quote-gate-v1",{"reason":"The excerpt states the requested fact.","supported":True}),
])
def test_strategy_routes_schema_and_copies_exact_source(mode,payload):
    client=Client(payload);s=ExtractiveAnswerService(Retriever(),client,**strategy_options(mode))
    result=s.ask("question")
    assert result['answer']=="Exact first source."
    assert result['answer_kind']=='source_excerpt'
    assert result['extraction']['source_id']=='S1'
    assert s.last_selection_output==json.dumps(payload)
    assert list(client.calls[0]['schema']['properties'])[0]=='reason'
    if mode=='quote-gate-v1':
        assert len(result['evidence'])==1 and len(s.last_context_summary['quote_candidates'])==1
        assert 'quote_id' not in client.calls[0]['schema']['properties']
    else:assert len(result['evidence'])==2


@pytest.mark.parametrize("mode,payload",[
    ("answerability-v1",{"reason":"No direct evidence.","decision":"insufficient_evidence","quote_id":None}),
    ("quote-gate-v1",{"reason":"No direct evidence.","supported":False}),
])
def test_negative_decision_becomes_real_refusal_with_no_excerpt(mode,payload):
    s=ExtractiveAnswerService(Retriever(),Client(payload),**strategy_options(mode));r=s.ask("unknown")
    assert r['status']=='insufficient_evidence' and r['answer'] is None
    assert r['citations']==[] and r['extraction'] is None


@pytest.mark.parametrize("payload",[
    {"reason":"r","decision":"supported","quote_id":None},
    {"reason":"r","decision":"insufficient_evidence","quote_id":"Q1"},
    {"reason":"r","decision":"supported","quote_id":"Q99"},
    {"reason":"r","decision":"other","quote_id":None},
    {"reason":" ","decision":"supported","quote_id":"Q1"},
    {"reason":"r"*241,"decision":"supported","quote_id":"Q1"},
])
def test_inconsistent_reasoned_output_is_error_not_refusal(payload):
    with pytest.raises(InvalidModelOutput):reasoned_selection(json.dumps(payload),[{"id":"Q1"}])


@pytest.mark.parametrize("raw",['{"reason":"r","supported":1}',
    '{"reason":"r","supported":false,"answer":"invented"}',
    '{"reason":"r","supported":true,"supported":false}'])
def test_gate_rejects_nonboolean_extra_fields_and_duplicates(raw):
    with pytest.raises(InvalidModelOutput):gated_selection(raw,[{"id":"Q1"}])


def test_gate_requires_one_quote_and_unknown_strategy_fails():
    with pytest.raises(InvalidModelOutput):gated_selection('{"reason":"r","supported":true}',[])
    with pytest.raises(ValueError):strategy_options('unknown')
    with pytest.raises(ValueError):load_answer_service('.',answer_mode='unknown')


@pytest.mark.parametrize("limit",[0,True,-1,1.5])
def test_invalid_quote_limit_fails_before_inference(limit):
    with pytest.raises(ValueError):ExtractiveAnswerService(Retriever(),Client({}),quote_limit=limit)
