"""Find repeated instructions without including their contents in reports."""

from hashlib import sha256
import re
from zlib import crc32


RUN = re.compile(
    r"^(?:sudo|python[\d.]*|cargo|go|npm|pnpm|yarn|git|make|docker|curl|bash|sh|"
    r"systemctl|pip|uv|pwsh|powershell|\.[/\\]\S+)\s+"
)
FENCE = re.compile(r"^`{3,}|^~{3,}")
UI_BLUEPRINT = re.compile(r"skills/me-ui/(?:brands/[^/]+/DESIGN|(?:styles|layouts)/[^/]+)\.md")


def _blocks(content):
    fence = ""
    start = 0
    paragraph = []
    for number, raw in enumerate(content.splitlines() + [""], 1):
        line = raw.strip()
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = ""
            else:
                yield "command", number, line
            continue
        marker = FENCE.match(line)
        item = line.startswith(("- ", "* ", "+ "))
        if paragraph and (marker or item or not line or line.startswith("#")):
            yield "prose", start, " ".join(paragraph)
            paragraph.clear()
        if marker:
            fence = marker.group()
        elif line:
            for command in re.findall(r"`([^`]+)`", line):
                yield "command", number, command
            if not line.startswith("#"):
                if not paragraph:
                    start = number
                paragraph.append(line)


class Scanner:
    def __init__(self):
        self.pairs: list[list[str]] = []
        self.signatures: list[str] = []
        self._reported = set()
        self._exact = {}
        self._index = {}

    def _report(self, first, here, old_digest, digest):
        if first != here and (first, here) not in self._reported:
            self._reported.add((first, here))
            self.pairs.append([first, here])
            self.signatures.append(sha256(b"".join(sorted((old_digest, digest)))).hexdigest())

    def add(self, name: str, content: str):
        # Only omit the template corpus from duplicate matching, not document inventory.
        if UI_BLUEPRINT.fullmatch(name.replace("\\", "/")):
            return
        for kind, number, block in _blocks(content):
            block = " ".join(block.split())
            if kind == "command":
                prompted = block.startswith("$ ")
                if prompted:
                    block = block[2:]
                if len(block) < 12 or not (prompted or RUN.match(block)):
                    continue
            elif len(block.encode()) < 36 or len(re.findall(r"\w", block)) < 12:
                continue
            here = f"{name}:{number}"
            key = sha256(f"{kind}\0{block}".encode()).digest()
            if key in self._exact:
                self._report(self._exact[key], here, key, key)
                continue
            self._exact[key] = here
            if kind == "prose" and 36 <= len(block) <= 2048:
                self._similar(block, here, key)

    def _similar(self, block, here, digest):
        # Stable bottom-k sketch. Bound each posting list even for shared templates.
        hashes = sorted({crc32(block[i:i + 4].encode()) for i in range(len(block) - 3)})
        grams = set(hashes[:96])
        if len(grams) < 12:
            return
        checked = set()
        best, score = None, 0
        for anchor in hashes[:4]:
            bucket = self._index.setdefault(anchor, [])
            for first, other, old_digest in bucket:
                if first in checked:
                    continue
                checked.add(first)
                similarity = 2 * len(grams & other) / (len(grams) + len(other))
                if similarity > score:
                    best, score = (first, old_digest), similarity
            if len(bucket) < 12:
                bucket.append((here, grams, digest))
        if score >= 0.86:
            self._report(best[0], here, best[1], digest)
