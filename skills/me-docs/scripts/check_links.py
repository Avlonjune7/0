"""Check local Markdown file links and common GitHub-style heading anchors."""

import argparse
from collections import Counter
import html
import json
import os
import re
import stat
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit


LABEL = r"\[(?P<label>(?:\\.|[^\[\]\\\n]|\[[^\[\]\n]*\])*)\]"
DESTINATION = r"(?P<target><[^<>\n]*>|(?:\\.|[^\s()<>\\]|\((?:\\.|[^\s()\\])*\))*)"
TITLE = r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?"""
INLINE = re.compile(r"(?<!\\)!?" + LABEL + r"\([ \t]*" + DESTINATION + TITLE + r"[ \t]*\)")
INLINE_START = re.compile(r"(?<!\\)!?" + LABEL + r"\(")
REFERENCE = re.compile(r"(?<!\\)!?" + LABEL + r"(?:\[(?P<reference>[^\[\]\n]*)\])?")
DEFINITION = re.compile(r"^ {0,3}" + LABEL + r":[ \t]*" + DESTINATION + TITLE + r"[ \t]*$")
DEFINITION_START = re.compile(r"^ {0,3}" + LABEL + ":")
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
LIST_ITEM = re.compile(r"^ {0,3}(?:[-+*]|[0-9]{1,9}[.)])(?P<gap> {1,4}(?! )| |$)")
INLINE_CODE = r"(?<![\\\x60])(\x60+)(?!\x60).*?(?<!\x60)\1(?!\x60)"
INLINE_CODE_OR_COMMENT = re.compile(INLINE_CODE + r"|<!--.*?(?:-->|$)", re.DOTALL)
ATX_HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+(.*?)|[ \t]*)$")
SETEXT_HEADING = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
EXPLICIT_ANCHOR = re.compile(
    r"""<[A-Za-z][^>\n]*?\s(?:id|name)\s*=\s*(['"])(.*?)\1[^>\n]*>""", re.IGNORECASE
)
PUNCTUATION_ESCAPE = re.compile(r"\\([!-/:-@\[-\x60{-~])")
LIMITS = (
    "Checks the listed Markdown files and opens linked Markdown targets only for anchors.",
    "Skips root PRIVATE.md and ssh.md as both input files and link targets.",
    "Checks common inline and reference links, including image paths, with single-line destinations.",
    "Anchor checks use common GitHub-style ATX/Setext headings and quoted HTML id/name attributes.",
    "External URLs, HTML links, custom rendering, and advanced Markdown syntax are unverified.",
)


def blank(match):
    return re.sub(r"[^\r\n]", " ", match.group())


def prose_lines(content):
    """Return prose aligned to the input line numbers."""
    lines = []
    fence = None
    list_indents = [0]
    in_comment = False
    for line in content.splitlines():
        if not in_comment:
            text = line.lstrip(" \t")
            indent = len(line[:len(line) - len(text)].expandtabs(4))
            if not fence and text:
                while list_indents[-1] > indent:
                    list_indents.pop()
            line = " " * (indent - list_indents[-1]) + text
            if not fence:
                item = LIST_ITEM.match(line)
                if item:
                    width = item.start("gap") + len(item["gap"] or " ")
                    list_indents.append(list_indents[-1] + width)
                    line = line[item.end():]
        if fence:
            marker = FENCE.match(line)
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            lines.append("")
            continue
        if in_comment:
            end = line.find("-->")
            if end == -1:
                lines.append("")
                continue
            line = " " * (end + 3) + line[end + 3:]
            in_comment = False
        marker = FENCE.match(line)
        if marker:
            fence = marker[1]
            lines.append("")
            continue
        if line.startswith(("    ", "\t")):
            lines.append("")
            continue
        cleaned = []
        pos = 0
        for match in INLINE_CODE_OR_COMMENT.finditer(line):
            cleaned.append(line[pos:match.start()])
            if match[1]:
                cleaned.append(match.group())
            else:
                cleaned.append(blank(match))
                if not match.group().endswith("-->"):
                    in_comment = True
            pos = match.end()
        cleaned.append(line[pos:])
        lines.append("".join(cleaned))
    return lines


def anchors(lines):
    result = set()
    plain = set()
    previous = ""
    for line in lines:
        anchor_line = INLINE_CODE_OR_COMMENT.sub(blank, line)
        for match in EXPLICIT_ANCHOR.finditer(anchor_line):
            result.add(html.unescape(match[2]))
        heading = ATX_HEADING.match(line)
        if heading:
            title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[1] or "")
        elif previous and SETEXT_HEADING.fullmatch(line):
            title = previous
        else:
            previous = line.strip()
            continue
        previous = ""
        title = INLINE.sub(lambda match: match["label"], title)
        title = re.sub(r"<[^>]+>", "", title)
        title = re.sub(r"(?<!\w)(__?|[*~]+)(.+?)\1(?!\w)", r"\2", title)
        title = html.unescape(PUNCTUATION_ESCAPE.sub(r"\1", title)).strip().lower()
        slug = "".join(
            "-" if char in " \t" else char
            for char in title
            if char in " \t-_" or unicodedata.category(char)[0] in "LMN"
        )
        candidate = slug
        suffix = 1
        while candidate in plain:
            candidate = f"{slug}-{suffix}"
            suffix += 1
        plain.add(candidate)
    return result | plain


def reference_key(value):
    return " ".join(value.split()).casefold()


def find_links(lines):
    # Match syntax on the mask, but keep code spans as part of reference names.
    masked = INLINE_CODE_OR_COMMENT.sub(blank, "\n".join(lines)).split("\n")
    definitions = {}
    body = []
    for line_no, line in enumerate(masked, 1):
        if "[" not in line:
            continue
        definition = DEFINITION.match(line)
        if definition:
            label = lines[line_no - 1][slice(*definition.span("label"))]
            definitions.setdefault(reference_key(label), definition["target"])
        elif DEFINITION_START.match(line):
            yield line_no, line.strip(), "unsupported reference definition"
        else:
            body.append((line_no, line))
    for line_no, line in body:
        for match in INLINE.finditer(line):
            yield line_no, match["target"], None
        remaining = INLINE.sub(blank, line)
        for match in INLINE_START.finditer(remaining):
            yield line_no, match.group(), "unsupported inline destination"
        remaining = INLINE_START.sub(blank, remaining)
        for match in REFERENCE.finditer(remaining):
            group = "reference" if match["reference"] else "label"
            key = reference_key(lines[line_no - 1][slice(*match.span(group))])
            if key in definitions:
                yield line_no, definitions[key], None
            elif match["reference"] is not None:
                yield line_no, match.group(), "reference definition not found"


def document_path(path, root, *, listed_only=False):
    """Exclude local notes by both supplied name and resolved path."""
    def private(p):
        return p.name.casefold() in {"private.md", "ssh.md"} and p.parent.resolve() == root

    if listed_only:
        current = root
        for part in path.relative_to(root).parts:
            if part == "..":
                if current == root:
                    raise ValueError("outside the project root")
                current = current.parent
                continue
            if os.name == "nt" and os.path.isreserved(part):
                raise ValueError("reserved path")
            current /= part
            if private(current):
                return None
            info = current.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError("linked path")
        return current
    resolved = path.resolve()
    return None if private(path) or private(resolved) else resolved


def parse_local_target(target):
    """Parse a Markdown link target into (status, path, fragment, reason).

    status is one of: 'local', 'external', 'unverified'.
    """
    target = html.unescape(PUNCTUATION_ESCAPE.sub(r"\1", target.strip("<>")))
    if re.match(r"^[A-Za-z]:[/\\]", target):
        return "unverified", "", "", "absolute drive path"
    try:
        url = urlsplit(target)
        if url.scheme or url.netloc:
            return "external", "", "", None
        path = unquote(url.path, errors="strict")
        fragment = unquote(url.fragment, errors="strict")
        if "\\" in path or "\x00" in path:
            return "unverified", "", "", "unsupported path separator or character"
        return "local", path, fragment, None
    except (OSError, ValueError, RuntimeError):
        return "unverified", "", "", "target could not be resolved or accessed"


def inspect_target(source, target, root, anchor_cache, documents, *, listed_only=False):
    status, path, fragment, reason = parse_local_target(target)
    if status != "local":
        return status, reason
    try:
        base = root if path.startswith("/") else source.parent
        destination = document_path(base / path.lstrip("/"), root, listed_only=listed_only) if path else source
        if destination is None:
            return "private", None
        if not destination.is_relative_to(root):
            return "unverified", "target outside the project root"
        destination.stat()
    except (FileNotFoundError, NotADirectoryError):
        return "broken", "target does not exist"
    except (OSError, ValueError, RuntimeError):
        return "unverified", "target could not be resolved or accessed"
    if not fragment:
        return "ok", None
    if not destination.is_file() or destination.suffix.lower() not in {".md", ".markdown"}:
        return "unverified", "anchor belongs to a non-Markdown target"
    if destination not in anchor_cache:
        try:
            lines = documents.get(destination)
            if lines is None:
                if listed_only:
                    return "unverified", "anchor target outside the scanned Markdown inputs"
                lines = prose_lines(destination.read_text(encoding="utf-8-sig"))
            anchor_cache[destination] = anchors(lines)
        except (OSError, UnicodeError):
            return "unverified", "target Markdown could not be read as UTF-8"
    if fragment not in anchor_cache[destination]:
        return "broken", "Markdown anchor does not exist"
    return "ok", None


def check_files(root, files, *, listed_only=False):
    """A scoped scanner can restrict anchor checks to its preselected Markdown inputs."""
    report = {"files": [], "checked": 0, "skipped_external": 0, "skipped_private": 0, "broken": [], "unverified": [],
              "input_errors": [], "limits": LIMITS}
    if listed_only:
        report["limits"] = ("Only listed Markdown inputs are opened, including for anchors.", *LIMITS[1:])
    input_error_types = Counter()
    try:
        resolved_root = Path(root).resolve(strict=True)
        if not resolved_root.is_dir():
            raise NotADirectoryError("project root must be a directory")
    except (OSError, ValueError, RuntimeError) as error:
        report["input_errors"].append({"file": str(root), "reason": str(error)})
        input_error_types[type(error).__name__] += 1
        resolved_root = None
    if not report["input_errors"]:
        documents = {}
        for supplied in files:
            try:
                source = document_path(resolved_root / supplied, resolved_root, listed_only=listed_only)
                if source is None:
                    report["skipped_private"] += 1
                    continue
                if not source.is_relative_to(resolved_root) or source.suffix.lower() not in {".md", ".markdown"}:
                    raise ValueError("expected a Markdown file inside the project root")
                if source not in documents:
                    documents[source] = prose_lines(source.read_text(encoding="utf-8-sig"))
            except (OSError, ValueError, RuntimeError) as error:
                report["input_errors"].append({"file": str(supplied), "reason": str(error)})
                input_error_types[type(error).__name__] += 1
        anchor_cache = {}
        for source, lines in documents.items():
            path = source.relative_to(resolved_root).as_posix()
            report["files"].append(path)
            for line_no, target, reason in find_links(lines):
                status, reason = (
                    ("unverified", reason)
                    if reason
                    else inspect_target(source, target, resolved_root, anchor_cache, documents, listed_only=listed_only)
                )
                if status in {"external", "private"}:
                    report[f"skipped_{status}"] += 1
                    continue
                if status in {"ok", "broken"}:
                    report["checked"] += 1
                if status in {"broken", "unverified"}:
                    report[status].append({"file": path, "line": line_no, "target": target, "reason": reason})
    report["error_summary"] = {
        "broken": Counter(item["reason"] for item in report["broken"]),
        "unverified": Counter(item["reason"] for item in report["unverified"]),
        "input_errors": input_error_types,
    }
    return report


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Exit 0: local checks passed. Exit 1: broken or unverified local links. Exit 2: input error. "
        "Check the JSON unverified entries, error_summary, and limits for coverage gaps.",
    )
    parser.add_argument(
        "--root", type=Path, default=Path.cwd(),
        help="project root (default: current directory), also used for links starting with /",
    )
    parser.add_argument(
        "--summary-only", action="store_true",
        help="omit per-item broken/unverified/input_errors details and output counts with error_summary only",
    )
    parser.add_argument("files", type=Path, nargs="+", help="Markdown files relative to --root or absolute")
    args = parser.parse_args()
    report = check_files(args.root, args.files)
    exit_code = 2 if report["input_errors"] else int(bool(report["broken"] or report["unverified"]))
    if args.summary_only:
        for key, count in (("files", "file_count"), ("broken", "broken_count"),
                           ("unverified", "unverified_count"), ("input_errors", "input_error_count")):
            report[count] = len(report.pop(key))
    print(json.dumps(report, ensure_ascii=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
