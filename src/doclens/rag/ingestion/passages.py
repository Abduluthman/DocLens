"""Small, source-preserving RST splitter for our curated Flask corpus.

This is not a general Sphinx parser. Headings must be unindented and
underlined. Inline markup and directives are preserved for inspection.
"""
import hashlib
import json
from pathlib import Path

EXTRACTOR_VERSION = "rst-lines-v1"


def heading_at(lines, index):
    if index + 1 >= len(lines):
        return None
    title, rule = lines[index], lines[index + 1]
    if not title.strip() or title[0].isspace() or not rule:
        return None
    if rule[0] in "=-~^:+*#" and len(set(rule)) == 1 and len(rule) >= len(title):
        return rule[0]
    return None


def split_rst(text, target_chars=1600):
    """Yield (heading path, start line, end line, text); lines are 1-based.

    The character target is soft: an indivisible block may exceed it.
    Blank lines inside indented code never form split boundaries.
    """
    if target_chars < 1:
        raise ValueError("target_chars must be positive")
    lines = text.splitlines()
    sections, hierarchy, levels = [], [], {}
    start, index = 0, 0
    while index < len(lines):
        style = heading_at(lines, index)
        if style:
            if start < index:
                sections.append((list(hierarchy), start, index))
            level = levels.setdefault(style, len(levels))
            hierarchy = hierarchy[:level] + [lines[index]]
            index += 2
            start = index
        else:
            index += 1
    sections.append((list(hierarchy), start, len(lines)))
    for headings, start, stop in sections:
        # Separate top-level paragraphs while retaining indented blocks
        # with their introducing paragraph or directive.
        boundaries = [start]
        for i in range(start + 1, stop):
            if lines[i].strip() and not lines[i][0].isspace() and not lines[i - 1].strip():
                boundaries.append(i)
        boundaries.append(stop)
        chunk_start, chunk_end = None, None
        for a, b in zip(boundaries, boundaries[1:]):
            if not any(line.strip() for line in lines[a:b]):
                continue
            if chunk_start is not None and len("\n".join(lines[chunk_start:b])) > target_chars:
                yield _span(lines, headings, chunk_start, chunk_end)
                chunk_start = None
            if chunk_start is None:
                chunk_start = a
            chunk_end = b
        if chunk_start is not None:
            yield _span(lines, headings, chunk_start, chunk_end)


def _span(lines, headings, start, end):
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return headings, start + 1, end, "\n".join(lines[start:end])


def extract_corpus(manifest_path, raw_dir, output_path, target_chars=1600):
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    passages = []
    for item in manifest["files"]:
        if item["kind"] != "documentation":
            continue
        content = (Path(raw_dir) / item["filename"]).read_bytes()
        if hashlib.sha256(content).hexdigest() != item["sha256"]:
            raise ValueError(f"Source checksum mismatch: {item['filename']}")
        for headings, start, end, text in split_rst(content.decode("utf-8"), target_chars):
            identity = json.dumps([EXTRACTOR_VERSION, manifest["commit"], item["id"], start, end, text], ensure_ascii=False)
            passages.append({
                "id": hashlib.sha256(identity.encode("utf-8")).hexdigest(),
                "document_id": item["id"], "headings": headings,
                "start_line": start, "end_line": end, "text": text,
                "source_url": item["source_url"] + f"#L{start}-L{end}",
                "release": manifest["release"], "commit": manifest["commit"],
                "source_sha256": item["sha256"], "extractor_version": EXTRACTOR_VERSION,
            })
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(".tmp")
    temporary.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages), encoding="utf-8")
    temporary.replace(output_path)
    return passages
