"""Shared between the standalone CLI and repository deployment."""
MANAGED = ("0-optimize", "0-review", "0-learn", "me-docs", "me-ui", "me-tools")
SKILLS = frozenset(MANAGED)
IMPLICIT = tuple(name for name in MANAGED if name.startswith("me-"))
