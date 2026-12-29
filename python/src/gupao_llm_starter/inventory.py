"""扫描 course/ 下全部 Python 文件的清单与第三方依赖。"""
from __future__ import annotations

import ast
import sys
from collections import defaultdict
from pathlib import Path

STDLIB = set(sys.stdlib_module_names)


def scan(root: Path) -> list[dict]:
    items: list[dict] = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        tree = ast.parse(source)
        imports: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imports.add(node.module.split(".")[0])
        items.append(
            {
                "path": rel,
                "area": rel.split("/", 1)[0],
                "lines": source.count("\n") + 1,
                "imports": sorted(name for name in imports if name not in STDLIB),
            }
        )
    return items


def summarize(items: list[dict]) -> dict:
    by_area: dict[str, int] = defaultdict(int)
    third_party: set[str] = set()
    for item in items:
        by_area[item["area"]] += 1
        third_party.update(item["imports"])
    return {
        "files": len(items),
        "areas": dict(sorted(by_area.items())),
        "third_party": sorted(third_party),
    }