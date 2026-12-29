"""仓库路径定位。"""
from __future__ import annotations

from pathlib import Path


def find_repo_root(start: Path | None = None) -> Path:
    """从 cwd 向上找到包含 course/archives 的仓库根目录。"""
    here = (start or Path.cwd()).resolve()
    for candidate in (here, *here.parents):
        if (candidate / "course" / "archives").is_dir():
            return candidate
    return Path(__file__).resolve().parents[3]


def course_root(start: Path | None = None) -> Path:
    return find_repo_root(start) / "course"