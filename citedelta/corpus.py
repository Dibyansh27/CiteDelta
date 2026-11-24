"""Read static Markdown sections and JSON values with inspectable provenance."""
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import hashlib
import json
import re


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def canonical(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, ensure_ascii=False, allow_nan=False)


def strict_json(text):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"Duplicate JSON key {key!r}")
            obj[key] = value
        return obj

    def invalid(value):
        raise ValueError(f"Invalid JSON constant {value}")

    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


@dataclass(frozen=True)
class Section:
    path: str
    heading: str
    first: int
    text: str

    @property
    def identity(self):
        return (self.path, self.heading)

    def ref(self, text=None, first=None):
        quote = self.text if text is None else text
        line = self.first if first is None else first
        return {"path": self.path, "heading": self.heading, "line": line,
                "end_line": line + max(0, len(quote.splitlines()) - 1),
                "quote": quote, "section_sha256": digest(self.text)}


def sections(path, text):
    stack = []
    body = []
    start = 1
    fence = None
    for line_no, line in enumerate(text.splitlines() + [None], 1):
        heading = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line) if line is not None and not fence else None
        if heading or line is None:
            if any(row.strip() for row in body):
                yield Section(path, " / ".join(title for _, title in stack), start, "\n".join(body))
            if line is None:
                return
            level, title = len(heading[1]), re.sub(r"\s+#+$", "", heading[2])
            stack = [(n, t) for n, t in stack if n < level] + [(level, title)]
            body, start = [], line_no + 1
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not marker[2].strip():
                fence = None
        body.append(line)


def safe_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("Use a relative, slash-separated source path.")
    p = PurePosixPath(value)
    if p.is_absolute() or ".." in p.parts or str(p) != value:
        raise ValueError(f"Invalid source path {value!r}")
    return value


def lookup(document, pointer):
    if not isinstance(pointer, str) or (pointer and not pointer.startswith("/")) or re.search(r"~(?![01])", pointer):
        raise ValueError("Invalid RFC 6901 JSON pointer.")
    value = document
    for raw in pointer.split("/")[1:]:
        key = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(value, dict) and key in value:
            value = value[key]
        elif isinstance(value, list) and re.fullmatch(r"0|[1-9][0-9]*", key) and int(key) < len(value):
            value = value[int(key)]
        else:
            return False, None
    return True, value


class Corpus:
    def __init__(self, root):
        self.root = Path(root)
        if not self.root.is_dir():
            raise ValueError(f"Snapshot directory missing: {root}")
        self.hashes, self.docs, self.sections = {}, {}, []
        for p in sorted(self.root.rglob("*")):
            if p.suffix.lower() not in {".md", ".json"} or not p.is_file() or p.is_symlink():
                continue
            if not p.resolve().is_relative_to(self.root.resolve()):
                continue
            rel = p.relative_to(self.root).as_posix()
            if any(part.startswith(".") for part in PurePosixPath(rel).parts):
                continue
            self.add(rel, p.read_bytes())

    @classmethod
    def from_blobs(cls, blobs):
        corpus = cls.__new__(cls)
        corpus.hashes, corpus.docs, corpus.sections = {}, {}, []
        for path, data in blobs:
            corpus.add(path, data)
        return corpus

    def add(self, rel, data):
        text = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        self.hashes[rel] = digest(text)
        if PurePosixPath(rel).suffix.lower() == ".md":
            self.sections.extend(sections(rel, text))
        else:
            self.docs[rel] = strict_json(text)

    def find(self, path, heading):
        return [s for s in self.sections if s.identity == (path, heading)]


def table_cell(section, column):
    """Read one unambiguous single-data-row pipe table outside fenced code."""
    lines = section.text.splitlines()
    hits = []
    fence = None
    for idx, line in enumerate(lines):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if fence or idx + 2 >= len(lines) or not line.strip().startswith("|"):
            continue
        def cells(row):
            return [v.strip() for v in re.split(r"(?<!\\)\|", row.strip().strip("|"))]
        headers = cells(line)
        if column not in headers or headers.count(column) != 1:
            continue
        sep = cells(lines[idx + 1])
        data = cells(lines[idx + 2])
        if len(sep) != len(headers) or not all(re.fullmatch(r":?-{3,}:?", c) for c in sep):
            continue
        if len(data) != len(headers) or not lines[idx + 2].strip().startswith("|"):
            continue
        if idx + 3 < len(lines) and lines[idx + 3].strip().startswith("|"):
            continue
        value = data[headers.index(column)].strip("`")
        hits.append((value, section.ref("\n".join(lines[idx:idx + 3]), section.first + idx)))
    return hits[0] if len(hits) == 1 else None
