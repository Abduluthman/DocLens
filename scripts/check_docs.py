"""Offline checks for local Markdown targets/anchors in the published docs."""
from collections import Counter
from html import unescape
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]\n]*\]\((<[^>\n]+>|[^\s)]+)(?:[ \t]+[\"'][^\"']*[\"'])?\)")
REFERENCE = re.compile(r"(?m)^[ ]{0,3}\[[^\]]+\]:[ \t]*(<[^>]+>|[^\s]+)")


def prose(text):
    lines=[]; fence=None
    for line in text.splitlines():
        marker=re.match(r"^\s*(`{3,}|~{3,})",line)
        if marker:
            token=marker.group(1)[0]
            if fence is None:fence=token
            elif fence==token:fence=None
            continue
        if fence is None:lines.append(line)
    return "\n".join(lines)


def anchors(path):
    text=path.read_text(encoding="utf-8")
    result=set(re.findall(r"\b(?:id|name)=[\"']([^\"']+)[\"']",text))
    if path.suffix.lower() not in (".md",".markdown"):return result
    seen=Counter()
    for line in prose(text).splitlines():
        heading=re.match(r"^ {0,3}#{1,6}\s+(.+?)(?:\s+#+)?$",line)
        if not heading:continue
        label=re.sub(r"\[([^]]+)\]\([^)]+\)",r"\1",heading.group(1))
        label=re.sub(r"<[^>]*>","",label)
        label=unescape(label).lower().replace("`","")
        slug=re.sub(r"[^\w\- ]","",label)
        slug=slug.replace(" ","-")
        number=seen[slug];seen[slug]+=1
        result.add(slug+(f"-{number}" if number else ""))
    return result


def main():
    files={ROOT/"README.md",ROOT/"evaluation/README.md",ROOT/"scripts/README.md"}
    files.update((ROOT/"docs").rglob("*.md"));files.update((ROOT/"design-kit").rglob("*.md"))
    failures=[];checked=0;cache={}
    for path in sorted(files):
        text=prose(path.read_text(encoding="utf-8"))
        targets=[m.group(1) for pattern in (LINK,REFERENCE) for m in pattern.finditer(text)]
        for raw in targets:
            value=raw[1:-1] if raw.startswith("<") else raw
            url=urlsplit(value)
            if url.scheme or url.netloc:continue
            target=(ROOT/unquote(url.path).lstrip("/")) if url.path.startswith("/") else (path.parent/unquote(url.path) if url.path else path)
            target=target.resolve();checked+=1
            label=f"{path.relative_to(ROOT).as_posix()}: {value}"
            if not target.is_relative_to(ROOT):failures.append(label+" escapes repository");continue
            if not target.exists():failures.append(label+" missing target");continue
            if url.fragment and target.suffix.lower() in (".md",".markdown",".html"):
                if target not in cache:cache[target]=anchors(target)
                if unquote(url.fragment) not in cache[target]:failures.append(label+" missing anchor")
    for failure in failures:print(failure)
    print(f"Checked {len(files)} Markdown documents and {checked} local targets/anchors; {len(failures)} failures.")
    return bool(failures)


if __name__=="__main__":raise SystemExit(main())
