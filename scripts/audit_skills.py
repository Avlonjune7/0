"""Entry wrapper that delegates to skills/0-learn/scripts/audit_skills.py."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills" / "0-learn" / "scripts" / "audit_skills.py"), run_name="__main__")
