from __future__ import annotations

import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
import shutil


def atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=path.parent,
        delete=False,
    ) as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)

    os.replace(temp_path, path)


def disk_usage(path: str | None = None) -> dict[str, object]:
    target = Path(path).resolve() if path else Path.cwd().anchor or "/"
    usage = shutil.disk_usage(target)
    total = usage.total
    used = usage.used
    free = usage.free

    return {
        "path": str(target),
        "total_bytes": total,
        "used_bytes": used,
        "free_bytes": free,
    }


@contextmanager
def temporary_script(content: str, suffix: str) -> Iterator[Path]:
    fd, raw_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    path = Path(raw_path)
    try:
        path.write_text(content, encoding="utf-8")
        yield path
    finally:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
