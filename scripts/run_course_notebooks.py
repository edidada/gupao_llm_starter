"""在 GitHub Actions 的 CPU 环境里逐个运行课程 Notebook，把运行结果打印到日志并生成 Markdown 结果。

用法:
    python scripts/run_course_notebooks.py --out run-results

只跑离线 CPU 可执行的基础章节 Notebook（Python 基础、NumPy、Matplotlib、Pandas、Seaborn）。
交互输入、Shell 魔法命令和缺失的数据文件会被跳过或记录为失败，不影响后续单元。
"""
from __future__ import annotations

import argparse
import ast
import builtins
import io
import json
import os
import re
import signal
import traceback
import warnings
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

warnings.filterwarnings("ignore")

CELL_TIMEOUT = 30
OUTPUT_LIMIT = 1200
LOG_LIMIT = 500

GROUPS = [
    ("python-basic", "course/archives/Python基础代码"),
    ("python-full", "course/10"),
    ("numpy", "course/archives/numpy代码"),
    ("matplotlib", "course/archives/Matplotlib绘图"),
    ("pandas", "course/archives/1_Pandas(1)(1)"),
    ("seaborn", "course/11/Seaborn"),
]


class CellTimeout(Exception):
    pass


def _alarm_handler(signum, frame):
    raise CellTimeout(f"单个单元执行超过 {CELL_TIMEOUT} 秒")


def _ci_input(*args, **kwargs):
    raise EOFError("Notebook 需要交互输入，CI 无法提供")


def trunc(text: str, limit: int) -> str:
    text = text.rstrip()
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n...（已截断，共 {len(text)} 字符）"


def display_text(value) -> str:
    try:
        text = repr(value)
    except Exception as exc:  # pragma: no cover
        text = f"<repr 失败: {exc}>"
    return trunc(text, OUTPUT_LIMIT)


def make_namespace() -> dict:
    def display(*objs, **kwargs):
        for obj in objs:
            print(display_text(obj))

    return {
        "__name__": "__main__",
        "display": display,
        "get_ipython": lambda: None,
    }


def prepare_cell(src: str, cwd: Path) -> dict:
    """把 Notebook 单元整理成可执行的 Python，返回 action/code/output/note。"""
    lines = src.splitlines()
    notes: list[str] = []
    pre_output: list[str] = []

    if lines and lines[0].lstrip().startswith("%%"):
        magic = lines[0].strip()
        body = "\n".join(lines[1:])
        if magic.startswith("%%writefile"):
            name = magic[len("%%writefile"):].strip().strip('"').strip("'")
            target = cwd / name
            target.write_text(body, encoding="utf-8")
            size = len(body.encode("utf-8"))
            return {"action": "writefile", "code": "", "output": f"[writefile] {name}（{size} 字节）", "note": ""}
        if magic.startswith("%%capture"):
            lines = lines[1:]
        else:
            notes.append(f"未知单元魔法已忽略: {magic}")
            lines = lines[1:]

    out_lines: list[str] = []
    for line in lines:
        s = line.strip()
        if s.startswith(("%pip", "%conda", "%matplotlib")):
            continue
        if s.startswith("%pylab"):
            out_lines.append("import numpy as np")
            out_lines.append("import matplotlib.pyplot as plt")
            continue
        if s.startswith("%run "):
            fname = s[len("%run "):].strip().split()[0].strip('"')
            out_lines.append(
                f"exec(compile(open({fname!r}, encoding='utf-8').read(), {fname!r}, 'exec'), globals())"
            )
            continue
        if s.startswith("!"):
            cmd = s[1:].strip()
            m = re.match(r"^(?:type|cat)\s+(.+)$", cmd)
            if m:
                fname = m.group(1).strip().strip('"').strip("'")
                fpath = cwd / fname
                if fpath.exists():
                    content = fpath.read_text(encoding="utf-8", errors="replace").splitlines()[:8]
                    pre_output.append(f"$ {cmd}\n" + "\n".join(content))
                else:
                    pre_output.append(f"$ {cmd} -> 文件不存在: {fname}")
            else:
                notes.append(f"Shell 命令已忽略: {cmd}")
            continue
        out_lines.append(line)

    code = "\n".join(out_lines)
    if not code.strip():
        return {"action": "skip", "code": "", "output": "\n".join(pre_output), "note": "; ".join(notes) or "空单元"}
    if re.search(r"(?<![\w.])input\s*\(", code):
        return {"action": "skip", "code": "", "output": "\n".join(pre_output), "note": "需要交互输入 input()"}
    return {"action": "run", "code": code, "output": "\n".join(pre_output), "note": "; ".join(notes)}


def execute_source(code: str, ns: dict) -> None:
    """执行一个单元，并把最后一个表达式的结果像 Notebook 一样显示出来。"""
    tree = ast.parse(code, filename="<cell>", mode="exec")
    body = tree.body
    last = None
    if body and isinstance(body[-1], ast.Expr):
        last = ast.Expression(body[-1].value)
        body = body[:-1]
    module = ast.Module(body=body, type_ignores=[])
    exec(compile(module, "<cell>", "exec"), ns)
    if last is not None and not code.rstrip().endswith(";"):
        value = eval(compile(last, "<cell>", "eval"), ns)
        if value is not None:
            print(display_text(value))


def run_notebook(path: Path, root: Path) -> list[dict]:
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    code_cells = ["".join(c.get("source", [])) for c in doc.get("cells", []) if c.get("cell_type") == "code"]
    ns = make_namespace()
    records: list[dict] = []
    cwd = path.parent
    old_cwd = os.getcwd()
    old_input = builtins.input
    os.chdir(cwd)
    builtins.input = _ci_input
    alarm_ok = hasattr(signal, "SIGALRM")
    if alarm_ok:
        signal.signal(signal.SIGALRM, _alarm_handler)
    try:
        for idx, src in enumerate(code_cells, 1):
            rec = {"idx": idx, "source": src, "status": "ok", "output": "", "note": ""}
            try:
                plan = prepare_cell(src, cwd)
                rec["note"] = plan.get("note", "")
                if plan["action"] == "writefile":
                    rec["output"] = plan["output"]
                elif plan["action"] == "skip":
                    rec["status"] = "skip"
                    rec["output"] = plan["output"]
                else:
                    buf = io.StringIO()
                    if plan.get("output"):
                        buf.write(plan["output"] + "\n")
                    try:
                        with redirect_stdout(buf), redirect_stderr(buf):
                            if alarm_ok:
                                signal.alarm(CELL_TIMEOUT)
                            execute_source(plan["code"], ns)
                    except CellTimeout as exc:
                        rec["status"] = "timeout"
                        buf.write(f"\n[超时] {exc}")
                    except BaseException:
                        rec["status"] = "fail"
                        buf.write("\n[异常] " + traceback.format_exc(limit=3))
                    finally:
                        if alarm_ok:
                            signal.alarm(0)
                        plt.close("all")
                    rec["output"] = buf.getvalue()
            except BaseException:
                rec["status"] = "fail"
                rec["output"] += "\n[异常] " + traceback.format_exc(limit=3)
            records.append(rec)
    finally:
        os.chdir(old_cwd)
        builtins.input = old_input
    return records


def counts_of(records: list[dict]) -> dict:
    counts = {"ok": 0, "skip": 0, "fail": 0, "timeout": 0}
    for r in records:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return counts


def notebook_markdown(rel: str, records: list[dict]) -> str:
    lines = [f"# {rel}", ""]
    for r in records:
        head = f"## Cell {r['idx']} · {r['status']}"
        if r["note"]:
            head += f" · {r['note']}"
        lines.append(head)
        lines.append("```python")
        lines.append(r["source"].rstrip())
        lines.append("```")
        if r["output"].strip():
            lines.append("```text")
            lines.append(trunc(r["output"], 4000))
            lines.append("```")
        lines.append("")
    return "\n".join(lines)


def print_notebook_log(group: str, name: str, records: list[dict]) -> None:
    c = counts_of(records)
    print(f"\n=== [{group}] {name} | ok={c['ok']} skip={c['skip']} fail={c['fail']} timeout={c['timeout']} ===")
    for r in records:
        tag = f"[C{r['idx']:02d} {r['status']}]"
        if r["status"] in ("ok", "writefile") and r["output"].strip():
            print(tag + " " + trunc(r["output"], LOG_LIMIT).replace("\n", "\n    "))
        elif r["status"] == "ok":
            print(tag + " (无输出)")
        elif r["status"] == "skip":
            if r["output"].strip():
                print(tag + " " + trunc(r["output"], LOG_LIMIT).replace("\n", "\n    "))
            print(tag + f" 跳过: {r['note']}")
        else:
            tail = "\n".join(r["output"].strip().splitlines()[-4:])
            print(tag + " " + trunc(tail, 400).replace("\n", "\n    "))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="run-results")
    ap.add_argument("--group", action="append", help="只跑指定分组，可重复")
    args = ap.parse_args()

    root = Path(__file__).resolve().parents[1]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    summary_rows = []
    total = {"ok": 0, "skip": 0, "fail": 0, "timeout": 0, "notebooks": 0}
    for group, rel_dir in GROUPS:
        if args.group and group not in args.group:
            continue
        base = root / rel_dir
        if not base.exists():
            print(f"[WARN] 目录不存在: {rel_dir}")
            continue
        notebooks = sorted(
            p for p in base.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts
        )
        print(f"\n########## 分组 {group}: {len(notebooks)} 个 Notebook ##########")
        for nb in notebooks:
            rel = nb.relative_to(root).as_posix()
            records = run_notebook(nb, root)
            print_notebook_log(group, nb.name, records)
            c = counts_of(records)
            total["ok"] += c["ok"]
            total["skip"] += c["skip"]
            total["fail"] += c["fail"]
            total["timeout"] += c["timeout"]
            total["notebooks"] += 1
            summary_rows.append((group, nb.name, c["ok"], c["skip"], c["fail"], c["timeout"], nb.relative_to(root).as_posix()))

            target = out_dir / group / nb.relative_to(base).with_suffix(".md")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(notebook_markdown(rel, records), encoding="utf-8")

    lines = ["# 课程 Notebook 运行结果", "", f"Notebook 数: {total['notebooks']}", ""]
    lines += [f"- 成功单元: {total['ok']}", f"- 跳过单元: {total['skip']}", f"- 失败单元: {total['fail']}", f"- 超时单元: {total['timeout']}", ""]
    lines += ["| 分组 | Notebook | ok | skip | fail | timeout |", "|---|---|---:|---:|---:|---:|"]
    for group, name, ok, skip, fail, timeout, _ in summary_rows:
        lines.append(f"| {group} | {name} | {ok} | {skip} | {fail} | {timeout} |")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("\n################ 汇总 ################")
    for group, name, ok, skip, fail, timeout, _ in summary_rows:
        print(f"{group:14s} {name:42s} ok={ok} skip={skip} fail={fail} timeout={timeout}")
    print(
        f"TOTAL notebooks={total['notebooks']} ok={total['ok']} skip={total['skip']} "
        f"fail={total['fail']} timeout={total['timeout']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())