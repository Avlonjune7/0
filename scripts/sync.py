#!/usr/bin/env python3
"""Synchronize local 0-* and me-* skills to this Git repository."""

from __future__ import annotations

import argparse
import os
import re
import runpy
import shutil
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

CATALOG_SCRIPT = "skills/0-learn/scripts/skill_catalog.py"
PROTECTED_FILES = {CATALOG_SCRIPT, CATALOG_SCRIPT.removesuffix(".py") + ".json"}
CATALOG = runpy.run_path(str(Path(__file__).resolve().parents[1] / CATALOG_SCRIPT))
ALL_SKILL_NAMES = CATALOG["SKILLS"]
DEFAULT_SKILLS_ROOT = r"D:\DATA\cc switch\skills"
IGNORED_NAMES = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    ".DS_Store",
    "Thumbs.db",
}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
PRIVATE_SUFFIXES = {".key", ".pem", ".p12", ".pfx", ".ppk"}
ENV_FILE_RE = re.compile(r"^\.env(?:\.|$)", re.IGNORECASE)
ENV_SAFE_RE = re.compile(r"^\.env\.(?:example|sample|template)$", re.IGNORECASE)
PRIVATE_NAME_RE = re.compile(r"^(?:id_(?:rsa|dsa|ecdsa|ed25519)|credentials\.json)$", re.IGNORECASE)
FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(?P<fields>.*?)^---[ \t]*\r?$", re.MULTILINE | re.DOTALL)


class SyncError(RuntimeError):
    """Raised when synchronization preconditions or validations fail."""


@dataclass(frozen=True)
class Change:
    action: str
    relative: str
    source: Path | None
    target: Path


def run_git(repo: Path, git_args: list[str], accepted: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess[bytes]:
    options = ["--no-optional-locks", "-C", str(repo)]
    # check-ignore consumes pathnames directly and rejects the literal pathspec flag.
    if git_args[0] != "check-ignore":
        options.append("--literal-pathspecs")
    proc = subprocess.run(
        ["git", *options, *git_args],
        capture_output=True,
        check=False,
    )
    if proc.returncode not in accepted:
        detail = (proc.stderr or proc.stdout).decode("utf-8", errors="replace").strip()
        suffix = f": {detail}" if detail else ""
        raise SyncError(f"git {git_args[0]} failed (exit {proc.returncode}){suffix}")
    return proc


def git_lines(repo: Path, git_args: list[str], accepted: tuple[int, ...] = (0,)) -> tuple[int, list[str]]:
    proc = run_git(repo, git_args, accepted=accepted)
    text = proc.stdout.decode("utf-8", errors="replace")
    return proc.returncode, text.splitlines()


def git_nul_entries(repo: Path, git_args: list[str]) -> list[str]:
    proc = run_git(repo, git_args)
    return [chunk.decode("utf-8") for chunk in proc.stdout.split(b"\x00") if chunk]


def is_reparse_or_symlink(path: Path) -> bool:
    if path.is_symlink():
        return True
    st = os.lstat(path)
    attrs = getattr(st, "st_file_attributes", 0)
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return bool(reparse and (attrs & reparse))


def assert_regular_path(path: Path) -> None:
    if is_reparse_or_symlink(path):
        raise SyncError(f"Symbolic links and junctions are outside the sync scope: {path}")


def clean_tracked_files(repo: Path, scope: list[str]) -> set[str]:
    _, status = git_lines(repo, ["status", "--porcelain=v1", "--untracked-files=all"])
    if status:
        raise SyncError("The checkout has local changes. Commit or move them before syncing.")
    tracked = set()
    for entry in git_nul_entries(repo, ["ls-files", "-v", "-z", "--", *scope]):
        if not entry.startswith("H "):
            raise SyncError(f"A tracked skill file has skip-worktree or assume-unchanged set: {entry[2:]}")
        tracked.add(entry[2:])
    return tracked


def files_identical(source: Path, target: Path) -> bool:
    if source.stat().st_size != target.stat().st_size:
        return False
    return source.read_bytes() == target.read_bytes()


def iter_source_files(directory: Path) -> list[Path]:
    result: list[Path] = []
    entries = sorted(os.scandir(directory), key=lambda e: e.name)
    for entry in entries:
        path = Path(entry.path)
        assert_regular_path(path)
        suffix = path.suffix.lower()
        if entry.name in IGNORED_NAMES or suffix in IGNORED_SUFFIXES:
            continue
        if (
            (ENV_FILE_RE.match(entry.name) and not ENV_SAFE_RE.match(entry.name))
            or PRIVATE_NAME_RE.match(entry.name)
            or suffix in PRIVATE_SUFFIXES
        ):
            raise SyncError(f"Review and remove the private-looking file before publishing: {path}")
        if entry.is_dir(follow_symlinks=False):
            result.extend(iter_source_files(path))
        else:
            result.append(path)
    return result


def resolve_target(repo: Path, relative: str, checked_dirs: set[str] | None = None) -> Path:
    parts = relative.split("/")
    target = repo
    for idx, part in enumerate(parts):
        if part in ("", ".", "..") or "\\" in part:
            raise SyncError(f"Unsafe relative path: {relative}")
        target = target / part
        is_dir_level = idx < len(parts) - 1
        key = os.path.normcase(str(target))
        if checked_dirs is not None and is_dir_level and key in checked_dirs:
            continue
        if not os.path.lexists(target):
            continue
        assert_regular_path(target)
        if target.is_dir() != is_dir_level:
            raise SyncError(f"A file or directory blocks the expected path: {target}")
        if checked_dirs is not None and is_dir_level:
            checked_dirs.add(key)
    return target


def paths_overlap(a: Path, b: Path) -> bool:
    norm_a = os.path.normcase(os.path.abspath(str(a))).rstrip("\\/")
    norm_b = os.path.normcase(os.path.abspath(str(b))).rstrip("\\/")
    sep = os.sep
    return norm_a == norm_b or norm_a.startswith(norm_b + sep) or norm_b.startswith(norm_a + sep)


def checked_origin(repo: Path) -> bytes:
    """Verify that the remote checked before copying is the sole push target."""
    fetch = run_git(repo, ["remote", "get-url", "origin"]).stdout.splitlines()
    push = run_git(repo, ["remote", "get-url", "--push", "--all", "origin"]).stdout.splitlines()
    if len(push) != 1 or not push[0] or push != fetch:
        raise SyncError("Expected one origin push URL matching the fetch URL. Nothing was pushed.")
    return push[0]


def remote_main(repo: Path) -> str:
    try:
        rows = git_lines(repo, ["ls-remote", "--exit-code", "--refs", "origin", "refs/heads/main"])[1]
    except SyncError:
        raise SyncError("Could not confirm origin/main.") from None
    if len(rows) != 1 or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\trefs/heads/main", rows[0]):
        raise SyncError("Unexpected origin/main response.")
    return rows[0].split("\t")[0]


def sync_skills(
    repo: Path,
    skills_root: Path,
    skills: list[str] | None = None,
    message: str = "Sync 0 skills",
    *,
    push: bool = False,
    preview: bool = False,
) -> list[str]:
    if not message:
        raise SyncError("Commit message must not be empty.")

    if skills:
        skill_names: list[str] = []
        seen: set[str] = set()
        for name in skills:
            if name not in ALL_SKILL_NAMES:
                raise SyncError(f"Unknown skill name: {name}. Allowed: {', '.join(ALL_SKILL_NAMES)}")
            if name not in seen:
                seen.add(name)
                skill_names.append(name)
    else:
        skill_names = list(ALL_SKILL_NAMES)

    scope = [f"skills/{name}" for name in skill_names]
    repo = repo.resolve()

    _, rev_info = git_lines(repo, ["rev-parse", "--show-toplevel", "HEAD", "--abbrev-ref", "HEAD"])
    if os.path.normcase(os.path.abspath(rev_info[0])) != os.path.normcase(str(repo)):
        raise SyncError("Run this script from its own Git checkout.")
    if rev_info[2] != "main":
        raise SyncError("Switch this checkout to main before syncing.")
    local_head = rev_info[1]
    tracked = clean_tracked_files(repo, scope)

    if not os.path.lexists(skills_root):
        raise SyncError(f"SkillsRoot does not exist: {skills_root}")
    assert_regular_path(skills_root)
    if not skills_root.is_dir():
        raise SyncError(f"SkillsRoot must be a directory: {skills_root}")
    source_root = skills_root.resolve()
    target_root = repo / "skills"
    if paths_overlap(source_root, target_root):
        raise SyncError("SkillsRoot and the repository skill directory must be separate.")

    checked_dirs: set[str] = set()
    source_paths: set[str] = set()
    changes: list[Change] = []

    for name in skill_names:
        source_dir = source_root / name
        if not os.path.lexists(source_dir):
            raise SyncError(f"Expected a skill directory: {source_dir}")
        assert_regular_path(source_dir)
        if not source_dir.is_dir():
            raise SyncError(f"Expected a skill directory: {source_dir}")

        files = iter_source_files(source_dir)
        entry_path = source_dir / "SKILL.md"
        if entry_path not in files:
            raise SyncError(f"{name} requires SKILL.md.")
        frontmatter = FRONTMATTER_RE.search(entry_path.read_text(encoding="utf-8"))
        name_re = re.compile(rf"^name:[ \t]+{re.escape(name)}[ \t]*\r?$", re.MULTILINE)
        if not frontmatter or not name_re.search(frontmatter.group("fields")):
            raise SyncError(f"SKILL.md must declare name: {name}")

        metadata_path = source_dir / "agents" / "openai.yaml"
        implicit = name in CATALOG["IMPLICIT_SKILLS"]
        if metadata_path in files:
            expected = str(implicit).lower()
            if not CATALOG["has_invocation_policy"](metadata_path.read_text(encoding="utf-8"), expected):
                raise SyncError(f"{name} must retain policy.allow_implicit_invocation: {expected}.")
        elif not implicit:
            raise SyncError(f"{name} requires agents/openai.yaml.")

        for src_file in files:
            rel_suffix = src_file.relative_to(source_dir).as_posix()
            relative = f"skills/{name}/{rel_suffix}"
            if relative.casefold() in PROTECTED_FILES:
                continue
            source_paths.add(relative)
            target = resolve_target(repo, relative, checked_dirs=checked_dirs)
            if target.is_file():
                if relative not in tracked:
                    raise SyncError(f"An ignored or untracked file blocks synchronization: {relative}")
                if files_identical(src_file, target):
                    continue
            changes.append(Change("Copy", relative, src_file, target))

    for relative in sorted(tracked):
        if relative.casefold() not in PROTECTED_FILES and relative not in source_paths:
            changes.append(Change("Remove", relative, None, resolve_target(repo, relative, checked_dirs=checked_dirs)))

    if preview:
        if not changes:
            return ["No skill files need synchronization."]
        return [f"{c.action} {c.relative}" for c in changes]

    remote_head: str | None = None
    if push:
        origin = checked_origin(repo)
        fetch = subprocess.run(
            ["git", "--no-optional-locks", "-C", str(repo), "fetch", "--no-tags", "--quiet", "origin", "refs/heads/main"],
            capture_output=True,
            check=False,
        )
        fetch_msg = (fetch.stderr + fetch.stdout).decode("utf-8", errors="replace").strip()
        if fetch.returncode == 0:
            _, fetched = git_lines(repo, ["rev-parse", "--verify", "FETCH_HEAD"])
            remote_head = fetched[0]
            if remote_head != local_head:
                ancestor_code, _ = git_lines(
                    repo,
                    ["merge-base", "--is-ancestor", remote_head, local_head],
                    accepted=(0, 1),
                )
                if ancestor_code != 0:
                    raise SyncError("origin/main has commits absent from this checkout. Integrate them before syncing.")
        elif fetch.returncode == 128 and "couldn't find remote ref" in fetch_msg:
            remote_head = None
        else:
            raise SyncError(f"git fetch failed (exit {fetch.returncode}): {fetch_msg}")

        if remote_head != local_head:
            pending = f"{remote_head}..{local_head}" if remote_head else local_head
            _, commits = git_lines(repo, ["log", "--oneline", "-n", "10", pending])
            raise SyncError(
                f"Pre-existing commits would be published ({pending}, latest 10 below). "
                "Review and push them separately before syncing.\n" + "\n".join(commits)
            )

    added = [c for c in changes if c.action == "Copy" and c.relative not in tracked]
    if added:
        code, ignored = git_lines(repo, ["check-ignore", "--", *[c.relative for c in added]], accepted=(0, 1))
        if code == 0:
            raise SyncError("A source file would be ignored by Git: " + ", ".join(ignored))

    for change in changes:
        # Recheck each path immediately before the filesystem operation.
        target = resolve_target(repo, change.relative)
        if change.action == "Remove":
            target.unlink()
        else:
            assert change.source is not None
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(change.source, target)

    output_lines: list[str] = []
    if changes:
        run_git(repo, ["add", "-A", "--", *scope])
        if added:
            indexed = set(git_nul_entries(repo, ["ls-files", "-z", "--", *scope]))
            missing = [c.relative for c in added if c.relative not in indexed]
            if missing:
                raise SyncError(
                    "A planned skill file was not staged (check nested .gitignore rules): " + ", ".join(missing)
                )
        diff_code, _ = git_lines(repo, ["diff", "--cached", "--quiet", "--", *scope], accepted=(0, 1))
        if diff_code == 1:
            _, commit_out = git_lines(repo, ["commit", "--only", "-m", message, "--", *scope])
            output_lines.extend(commit_out)
            local_head = git_lines(repo, ["rev-parse", "--verify", "HEAD"])[1][0]

    if push and remote_head != local_head:
        _, parents = git_lines(repo, ["show", "-s", "--format=%P", local_head])
        if parents != [remote_head]:
            raise SyncError("Local history changed during synchronization. Nothing was pushed.")
        if checked_origin(repo) != origin:
            raise SyncError("Origin changed during synchronization. Nothing was pushed.")
        _, push_out = git_lines(repo, ["push", "--no-follow-tags", "origin", f"{local_head}:refs/heads/main"])
        output_lines.extend(push_out)
        try:
            confirmed = checked_origin(repo) == origin and remote_main(repo) == local_head
        except SyncError:
            confirmed = False
        if not confirmed:
            raise SyncError("Push completed but origin/main could not be verified. Inspect the remote before retrying.")
        output_lines.append(f"Verified origin/main at {local_head}")

    return output_lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Synchronize local 0-* and me-* skills and commit locally by default.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--skills-root",
        default=DEFAULT_SKILLS_ROOT,
        help="Directory containing the managed 0-* and me-* skill folders.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        dest="skills",
        help="Optional subset of skill names to synchronize (repeatable; defaults to all managed skills).",
    )
    parser.add_argument(
        "-m",
        "--message",
        default="Sync 0 skills",
        help="Git commit message for the synchronized changes.",
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Push only the new synchronization commit to origin/main.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Show files that would change without modifying the worktree, index, or remote.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = Path(__file__).resolve().parent.parent
    try:
        lines = sync_skills(
            repo=repo,
            skills_root=Path(args.skills_root),
            skills=args.skills,
            message=args.message,
            push=args.push,
            preview=args.preview,
        )
    except SyncError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
