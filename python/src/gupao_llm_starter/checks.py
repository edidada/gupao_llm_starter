"""课程资料校验与离线 CPU 示例测试（原 scripts/check_course.py）。"""
from __future__ import annotations

import ast
import json
import runpy
from pathlib import Path
from unittest.mock import patch

import numpy as np
import yaml

from .paths import course_root


def _one(root: Path, name: str) -> Path:
    path, = root.rglob(name)
    return path


def _cells(root: Path, name: str) -> list[str]:
    doc = json.loads(_one(root, name).read_text(encoding="utf-8-sig"))
    return ["".join(c["source"]) for c in doc["cells"] if c["cell_type"] == "code"]


def compile_course_python(root: Path) -> int:
    """编译 course/ 下全部 Python 文件（原 workflows/course.yml 的 compileall 步骤）。"""
    files = sorted(root.rglob("*.py"))
    for path in files:
        compile(path.read_bytes(), str(path), "exec")
    return len(files)


def run_checks(root: Path | None = None) -> dict:
    root = Path(root) if root else course_root()
    results: dict = {}

    results["python_files"] = compile_course_python(root)
    print("Python files compiled:", results["python_files"])
    assert results["python_files"] >= 98

    notebooks = list(root.rglob("*.ipynb"))
    for path in notebooks:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
        assert isinstance(doc["cells"], list), path
        for cell in doc["cells"]:
            assert isinstance(cell["source"], (str, list)), path
    results["notebooks"] = len(notebooks)
    print("Notebook JSON:", len(notebooks))

    valid = html = 0
    for path in root.rglob("*.y*ml"):
        raw = path.read_text(encoding="utf-8-sig")
        if raw.lstrip().lower().startswith("<!doctype html"):
            html += 1
            print("HTML, not a workflow:", path.name)
            continue
        yaml.safe_load(raw)
        valid += 1
    results["yaml"] = valid
    results["html_as_yml"] = html
    print("YAML parsed:", valid, "HTML:", html)
    assert len(notebooks) >= 122 and valid >= 277 and html <= 18

    trie = runpy.run_path(str(_one(root, "easykmap_tree1.py")))
    tree = trie["build"]([("apple", 100), ("app", 50), ("application", 80)])
    assert [k for k, _ in trie["search"](tree, "app")] == ["apple", "application", "app"]
    assert trie["search"](tree, "missing") == []
    print("Trie ranking and missing prefix OK")

    scope: dict = {}
    for code in _cells(root, "4-排序.ipynb"):
        exec(code, scope)
    assert np.array_equal(scope["tang_array"][:, 2], [0, 0, 1, 6])
    print("NumPy sort notebook OK")

    scope = {}
    # Skip the pip magic and online Mermaid renderer. Execute the original graph.
    steps = _cells(root, "简单的图.ipynb")
    for code in steps[1:5]:
        exec(code.partition("# View")[0], scope)
    for value, expected in [(0.1, "高兴!"), (0.9, "悲伤!")]:
        with patch("random.random", return_value=value):
            result = eval(steps[5].strip(), scope)
        assert result["graph_state"] == "你好我很" + expected, result
    print("LangGraph both branches OK")

    scope = {}
    for code in _cells(root, "10-Python循环.ipynb"):
        exec(code, scope)
    assert scope["i"] == 11
    print("Python loop notebook OK")

    steps = _cells(root, "并行.ipynb")
    import sys
    import types

    module = types.ModuleType("_gupao_course_parallel_check")
    sys.modules[module.__name__] = module
    scope = module.__dict__
    try:
        for i in (2, 6, 8):
            exec(steps[i].partition("display(Image(")[0], scope)
            values = eval(steps[i + 1].strip(), scope)["state"]
            if i == 2:
                assert values == ["我是 D"], values
            else:
                assert values[0] == "我是 A" and values[-1] == "我是 D", values
                assert sorted(values[1:-1]) == (["我是 B", "我是 C"] if i == 6 else
                                                ["我是 B", "我是 B2", "我是 C"]), values
    finally:
        sys.modules.pop(module.__name__, None)
    print("LangGraph serial, parallel and join OK")

    # The original module performs unrelated top-level I/O on an absolute path.
    # Execute its actual function body against the downloaded workbook.
    import pandas as pd

    path = _one(root, "series_predict.py")
    fn, = [n for n in ast.parse(path.read_bytes()).body
           if isinstance(n, ast.FunctionDef) and n.name == "simple_moving_average"]
    scope = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), scope)
    prices = pd.read_excel(_one(root, "stock_data.xlsx"), sheet_name="中国银行")["Close"].dropna()
    averages = scope["simple_moving_average"](prices, 3)
    assert len(prices) >= 3 and averages.iloc[:2].isna().all()
    np.testing.assert_allclose(averages.iloc[2:], np.convolve(prices, np.ones(3) / 3, "valid"))
    print("Stock workbook rolling mean OK:", len(prices))

    results["ok"] = True
    return results


def main() -> int:
    run_checks()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())