import test from "node:test";
import assert from "node:assert/strict";
import { safeSourceUrl, validateResponse } from "../../src/doclens/web/static/answer-contract.mjs";

function response() {
  return {
    status: "answered",
    answer: "An answer [S1].",
    error: null,
    evidence: [
      {
        id: "S1",
        passage_id: "p1",
        text: "Literal source text",
        headings: ["Factories"],
        release: "3.1.2",
        source_url: "https://example.org/source",
      },
    ],
    citations: [{ id: "S1", passage_id: "p1", source_url: "https://example.org/source" }],
  };
}
test("complete source-linked answers and evidence gaps are accepted", () => {
  const value = response();
  assert.equal(validateResponse(value, true), value);
  assert.equal(
    validateResponse(
      { ...value, status: "insufficient_evidence", answer: null, citations: [] },
      true,
    ).status,
    "insufficient_evidence",
  );
});
test("citation identity, duplicate IDs and unreferenced answers fail closed", () => {
  for (const mutate of [
    (p) => (p.citations[0].passage_id = "other"),
    (p) => (p.citations[0].source_url = "https://other.org/"),
    (p) => (p.citations[0].id = "S2"),
    (p) => p.citations.push({ ...p.citations[0] }),
    (p) => p.evidence.push({ ...p.evidence[0] }),
    (p) => (p.citations = []),
  ]) {
    const value = response();
    mutate(value);
    assert.throws(() => validateResponse(value, true));
  }
});
test("business failures and HTTP errors cannot impersonate successful answers", () => {
  const error = {
    status: "error",
    answer: null,
    citations: [],
    evidence: [],
    error: { code: "insufficient_memory", message: "Free memory" },
  };
  assert.equal(validateResponse(error, false), error);
  assert.throws(() => validateResponse(error, true));
  assert.throws(() => validateResponse(response(), false));
  assert.throws(() => validateResponse({ ...response(), status: "insufficient_evidence" }, true));
  assert.throws(() => validateResponse({ status: "answered" }, true));
});
test("malformed evidence and oversized answers are rejected", () => {
  for (const mutate of [
    (p) => (p.evidence[0].text = null),
    (p) => (p.evidence[0].headings = [42]),
    (p) => (p.evidence[0].id = "S6"),
    (p) => (p.answer = "a".repeat(1601)),
    (p) => (p.error = {}),
  ]) {
    const value = response();
    mutate(value);
    assert.throws(() => validateResponse(value, true));
  }
});
test("only absolute credential-free HTTPS links are usable", () => {
  assert.equal(
    safeSourceUrl("https://example.org/source#L4-L20"),
    "https://example.org/source#L4-L20",
  );
  for (const url of [
    "javascript:alert(1)",
    "data:text/html,boom",
    "//example.org/",
    "http://example.org/",
    "https://name:secret@example.org/",
    null,
  ])
    assert.equal(safeSourceUrl(url), null);
});
test("markup remains literal data, never sanitised into a misleading answer", () => {
  const value = response();
  value.answer = "<img src=x onerror=alert(1)>";
  value.evidence[0].text = "<script>boom</script>";
  assert.equal(validateResponse(value, true).answer, value.answer);
});


test("extractive response must match one cited exact source slice, including Unicode", () => {
  const p = response();
  p.answer_kind = "source_excerpt";
  p.evidence[0].text = "\u{1F50D} exact quote ending";
  p.answer = "exact quote";
  p.extraction = { quote_id: "Q1", source_id: "S1", start_char: 2, end_char: 13 };
  assert.equal(validateResponse(p, true), p);
  for (const mutate of [
    x => x.answer += " fabricated",
    x => x.extraction.start_char = -1,
    x => x.extraction.end_char = 999,
    x => x.extraction.end_char = 2.5,
    x => x.extraction.source_id = "S2",
    x => x.answer_kind = "unknown",
    x => x.extraction = null,
  ]) {
    const changed = structuredClone(p); mutate(changed);
    assert.throws(() => validateResponse(changed, true));
  }
  assert.equal(validateResponse({...p, status: "insufficient_evidence", answer: null,
    citations: [], extraction: null}, true).status, "insufficient_evidence");
});
