# store.py — tiny persistent KV store (atomic JSON writes)
from __future__ import annotations
import json, os, tempfile
from pathlib import Path
from typing import Any, Dict

DATA_DIR = Path(".data")
DATA_DIR.mkdir(exist_ok=True)
STORE_FILE = DATA_DIR / "grow_store.json"

def _load() -> Dict[str, Any]:
    if STORE_FILE.exists():
        try:
            with STORE_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def _save(data: Dict[str, Any]) -> None:
    tmp = STORE_FILE.with_suffix(".tmp")
    with tempfile.NamedTemporaryFile("w", delete=False, dir=DATA_DIR, encoding="utf-8") as tf:
        json.dump(data, tf, ensure_ascii=False, indent=2)
        tmp_path = Path(tf.name)
    tmp_path.replace(STORE_FILE)

def write(key: str, val: Any) -> None:
    data = _load()
    if val in (None, ""):
        data.pop(key, None)
    else:
        data[key] = val
    _save(data)

def read(key: str, default: Any = None) -> Any:
    data = _load()
    return data.get(key, default)

def export(prefixes=("usecase.","accel.","play.")) -> Dict[str, Any]:
    data = _load()
    return {k: v for k, v in data.items() if any(k.startswith(p) for p in prefixes)}
