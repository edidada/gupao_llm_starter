"""Validate the imported files and exercise offline CPU examples."""
import json
import runpy
from pathlib import Path
from unittest.mock import patch

import numpy as np
import yaml

root = Path("course")


def one(name):
    path, = root.rglob(name)
    return path


def cells(name):
    doc = json.loads(one(name).read_text(encoding="utf-8-sig"))
    return ["".join(c["source"]) for c in doc["cells"] if c["cell_type"] == "code"]


notebooks = list(root.rglob("*.ipynb"))
for path in notebooks:
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    assert isinstance(doc["cells"], list), path
    for cell in doc["cells"]:
        assert isinstance(cell["source"], (str, list)), path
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
print("YAML parsed:", valid, "HTML:", html)
assert len(notebooks) >= 122 and valid >= 277 and html <= 18

trie = runpy.run_path(str(one("easykmap_tree1.py")))
tree = trie["build"]([("apple", 100), ("app", 50), ("application", 80)])
assert [k for k, _ in trie["search"](tree, "app")] == ["apple", "application", "app"]
assert trie["search"](tree, "missing") == []
print("Trie ranking and missing prefix OK")

scope = {}
for code in cells("4-排序.ipynb"):
    exec(code, scope)
assert np.array_equal(scope["tang_array"][:, 2], [0, 0, 1, 6])
print("NumPy sort notebook OK")

scope = {}
# Skip the pip magic and online Mermaid renderer. Execute the original graph.
steps = cells("简单的图.ipynb")
for code in steps[1:5]:
    exec(code.partition("# View")[0], scope)
for value, expected in [(0.1, "高兴!"), (0.9, "悲伤!")]:
    with patch("random.random", return_value=value):
        result = eval(steps[5].strip(), scope)
    assert result["graph_state"] == "你好我很" + expected, result
print("LangGraph both branches OK")

scope = {}
for code in cells("10-Python循环.ipynb"):
    exec(code, scope)
assert scope["i"] == 11
print("Python loop notebook OK")

scope = {}
steps = cells("并行.ipynb")
for i in (2, 6, 8):
    exec(steps[i].partition("display(Image(")[0], scope)
    values = eval(steps[i + 1].strip(), scope)["state"]
    if i == 2:
        assert values == ["我是 D"], values
    else:
        assert values[0] == "我是 A" and values[-1] == "我是 D", values
        assert sorted(values[1:-1]) == (["我是 B", "我是 C"] if i == 6 else
                                        ["我是 B", "我是 B2", "我是 C"]), values
print("LangGraph serial, parallel and join OK")

# The original module performs unrelated top-level I/O on an absolute path.
# Execute its actual function body against the downloaded workbook.
import ast
import pandas as pd

path = one("series_predict.py")
fn, = [n for n in ast.parse(path.read_bytes()).body
       if isinstance(n, ast.FunctionDef) and n.name == "simple_moving_average"]
scope = {}
exec(compile(ast.Module(body=[fn], type_ignores=[]), str(path), "exec"), scope)
prices = pd.read_excel(one("stock_data.xlsx"), sheet_name="中国银行")["Close"].dropna()
averages = scope["simple_moving_average"](prices, 3)
assert len(prices) >= 3 and averages.iloc[:2].isna().all()
np.testing.assert_allclose(averages.iloc[2:], np.convolve(prices, np.ones(3)/3, "valid"))
print("Stock workbook rolling mean OK:", len(prices))
