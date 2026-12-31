#!/usr/bin/env python3
"""Copy each plugin's skills into skills/, and index them in skills/index.json.

Claude Code follows the marketplace's pointers to each tool's own repo. OpenChamber's catalogue and OpenCode need the files
themselves, so they're copied here, by .github/workflows/sync-skills.yml. Never edit skills/ by hand: change it in the tool's repo.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OURS = re.compile(r"https://github\.com/rhizomatics/[\w.-]+\.git")
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def fetch(source: dict[str, str], into: Path) -> Path:
    """Clone the plugin's repo and return its skills folder."""
    url, path = source.get("url", ""), source.get("path", "")
    if source.get("source") != "git-subdir" or not OURS.fullmatch(url) or ".." in Path(path).parts or Path(path).is_absolute():
        raise SystemExit(f"not one of our repos, or not a git-subdir source: {source}")
    subprocess.run(["git", "clone", "--quiet", "--depth=1", url, str(into)], check=True)
    return into / path / "skills"


def main() -> None:
    plugins = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]
    with tempfile.TemporaryDirectory() as tmp:
        new = Path(tmp) / "skills"
        new.mkdir()
        index = []
        for number, plugin in enumerate(plugins):
            for skill in sorted(fetch(plugin["source"], Path(tmp) / str(number)).iterdir()):
                if not (skill / "SKILL.md").is_file():
                    continue
                if not NAME.fullmatch(skill.name) or (new / skill.name).exists():
                    raise SystemExit(f"{plugin['name']}: bad or repeated skill name {skill.name}")
                files = sorted(f for f in skill.rglob("*") if not f.is_dir())
                if any(f.is_symlink() for f in skill.rglob("*")):
                    raise SystemExit(f"{skill.name}: links can't be installed from a catalogue")
                shutil.copytree(skill, new / skill.name)
                names = [f.relative_to(skill).as_posix() for f in files]
                digest = hashlib.sha256()
                for name, file in zip(names, files, strict=True):
                    digest.update(f"{name}\0{file.stat().st_size}\0".encode() + file.read_bytes())
                # OpenCode downloads a skill again when its version changes
                index.append({"name": skill.name, "version": digest.hexdigest()[:12], "files": names})
        if not index:
            raise SystemExit("no skills found: leaving skills/ as it is")
        (new / "index.json").write_text(json.dumps({"skills": sorted(index, key=lambda s: s["name"])}, indent=2) + "\n")
        shutil.rmtree(ROOT / "skills", ignore_errors=True)
        shutil.copytree(new, ROOT / "skills")
    print("skills:", ", ".join(s["name"] for s in index), file=sys.stderr)


if __name__ == "__main__":
    main()
