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
assert len(notebooks) >= 99 and valid >= 277 and html <= 18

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
