import json
import os
from pathlib import Path

BASE_DIR = Path("sandbox")
ACTIVE_DIR = BASE_DIR / "active"
TRASH_DIR = BASE_DIR / "trash"
TRACES_FILE = BASE_DIR / "traces.json"


def init_sandbox() -> None:
    ACTIVE_DIR.mkdir(parents=True, exist_ok=True)
    TRASH_DIR.mkdir(parents=True, exist_ok=True)
    if not TRACES_FILE.exists():
        TRACES_FILE.write_text("[]", encoding="utf-8")


def logical_delete(filename: str) -> None:
    src = ACTIVE_DIR / filename
    if not src.exists():
        return
    dst = TRASH_DIR / filename
    src.replace(dst)

    traces = json.loads(TRACES_FILE.read_text(encoding="utf-8"))
    traces.append({"file": filename, "size": dst.stat().st_size, "status": "residual"})
    TRACES_FILE.write_text(json.dumps(traces, ensure_ascii=False, indent=2), encoding="utf-8")


def secure_wipe(filename: str, passes: int = 1) -> bool:
    target = TRASH_DIR / filename
    if not target.exists():
        return False
    size = target.stat().st_size
    with open(target, "r+b") as f:
        for _ in range(passes):
            f.seek(0)
            f.write(b"\x00" * size)
            f.flush()
            os.fsync(f.fileno())
    target.unlink()

    traces = json.loads(TRACES_FILE.read_text(encoding="utf-8"))
    for item in traces:
        if item["file"] == filename:
            item["status"] = "wiped"
    TRACES_FILE.write_text(json.dumps(traces, ensure_ascii=False, indent=2), encoding="utf-8")
    return True