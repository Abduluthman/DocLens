// Validate before rendering. All answer and evidence content remains plain text.
const isRecord = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
const isText = (value) => typeof value === "string" && value.trim().length > 0;
const sourceId = (value) => typeof value === "string" && /^S[1-5]$/.test(value);
export function safeSourceUrl(value) {
  if (typeof value !== "string") return null;
  try {
    const url = new URL(value);
    return url.protocol === "https:" && url.hostname && !url.username && !url.password
      ? url.href
      : null;
  } catch {
    return null;
  }
}
export function validateResponse(payload, httpOk) {
  const invalid = () => {
    throw new Error("invalid_response");
  };
  if (!isRecord(payload) || !Array.isArray(payload.citations) || !Array.isArray(payload.evidence))
    invalid();
  if (payload.status === "error") {
    if (
      httpOk ||
      payload.answer !== null ||
      payload.citations.length ||
      payload.evidence.length ||
      !isRecord(payload.error) ||
      !isText(payload.error.code)
    )
      invalid();
    return payload;
  }
  if (
    !httpOk ||
    !["answered", "insufficient_evidence"].includes(payload.status) ||
    payload.error !== null ||
    payload.evidence.length > 5 ||
    payload.citations.length > 5
  )
    invalid();
  const evidence = new Map(),
    passages = new Set();
  for (const entry of payload.evidence) {
    if (
      !isRecord(entry) ||
      !sourceId(entry.id) ||
      evidence.has(entry.id) ||
      !isText(entry.passage_id) ||
      passages.has(entry.passage_id) ||
      !isText(entry.text) ||
      !Array.isArray(entry.headings) ||
      entry.headings.some((h) => typeof h !== "string") ||
      typeof entry.release !== "string" ||
      typeof entry.source_url !== "string"
    )
      invalid();
    evidence.set(entry.id, entry);
    passages.add(entry.passage_id);
  }
  const cited = new Set();
  for (const citation of payload.citations) {
    if (!isRecord(citation) || !sourceId(citation.id) || cited.has(citation.id)) invalid();
    const entry = evidence.get(citation.id);
    if (
      !entry ||
      citation.passage_id !== entry.passage_id ||
      citation.source_url !== entry.source_url
    )
      invalid();
    cited.add(citation.id);
  }
  if (payload.status === "answered") {
    if (!isText(payload.answer) || Array.from(payload.answer).length > 1600 || !cited.size)
      invalid();
  } else if (payload.answer !== null || cited.size) invalid();
  if (payload.answer_kind !== undefined && payload.answer_kind !== "source_excerpt") invalid();
  if (payload.answer_kind === "source_excerpt") {
    const span = payload.extraction;
    if (payload.status === "insufficient_evidence") {
      if (span !== null) invalid();
    } else {
      if (!isRecord(span) || !/^Q[1-9][0-9]*$/.test(span.quote_id) || payload.citations.length !== 1)
        invalid();
      const entry = evidence.get(span.source_id);
      if (!entry || payload.citations[0].id !== span.source_id ||
          !Number.isInteger(span.start_char) || !Number.isInteger(span.end_char) ||
          span.start_char < 0 || span.end_char <= span.start_char) invalid();
      const points = Array.from(entry.text);
      if (span.end_char > points.length ||
          points.slice(span.start_char, span.end_char).join("") !== payload.answer) invalid();
    }
  } else if (payload.extraction !== undefined) invalid();
  return payload;
}
