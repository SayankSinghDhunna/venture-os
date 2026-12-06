"""Where the HQ is and which folders belong to which project.

Config lives at ~/.venture-os/config.json (override with VENTURE_OS_CONFIG):
{"hq": "/abs/hq", "projects": {"<slug>": {"name": "Display Name", "root": "/abs/path"}}}
"""
import json
import os
from pathlib import Path


def empty_config() -> dict:
    return {"hq": None, "projects": {}}


def config_path() -> Path:
    env = os.environ.get("VENTURE_OS_CONFIG")
    if env:
        return Path(env)
    return Path.home() / ".venture-os" / "config.json"


def load_config() -> dict:
    try:
        data = json.loads(config_path().read_text())
    except (OSError, ValueError):
        return empty_config()
    if not isinstance(data, dict) or not isinstance(data.get("projects"), dict):
        return empty_config()
    return {"hq": data.get("hq"), "projects": data["projects"]}


def save_config(cfg: dict) -> None:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2) + "\n")


def _under(path: str, root: str) -> bool:
    return path == root or path.startswith(root.rstrip("/") + "/")


def project_for_path(cfg: dict, path: str) -> "str | None":
    """Slug of the project whose folder contains `path`; the longest match wins."""
    real = os.path.realpath(path)
    best, best_len = None, -1
    hq = cfg.get("hq")
    for slug, proj in (cfg.get("projects") or {}).items():
        roots = []
        if isinstance(proj, dict) and proj.get("root"):
            roots.append(os.path.realpath(proj["root"]))
        if hq:
            roots.append(os.path.realpath(os.path.join(hq, "projects", slug)))
        for root in roots:
            if _under(real, root) and len(root) > best_len:
                best, best_len = slug, len(root)
    return best
