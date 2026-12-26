"""Process environment takes precedence over the untracked local file."""
import json
import os
from pathlib import Path

_path = Path(__file__).with_name("settings.local.json")
_local = json.loads(_path.read_text(encoding="utf-8-sig")) if _path.is_file() else {}


def setting(name, default=None):
    value = os.environ.get(name, _local.get(name, default))
    if not value and default is None:
        raise RuntimeError(f"Configure {name} in the environment or settings.local.json")
    return str(value)
