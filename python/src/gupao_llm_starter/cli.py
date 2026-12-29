"""gupao-course 命令行入口。"""
from __future__ import annotations

import argparse

from .paths import find_repo_root


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gupao-course", description="咕泡第五期 AI 大模型课程代码检查与运行")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="校验 course 资料并运行离线 CPU 示例")
    p_nb = sub.add_parser("notebooks", help="逐个运行基础章节 Notebook 并打印结果")
    p_nb.add_argument("--out", default="run-results")
    p_nb.add_argument("--group", action="append")
    sub.add_parser("rag-cpu", help="运行 RagHop 的 CPU 数值检查")
    sub.add_parser("inventory", help="列出 course Python 文件清单摘要")
    args = parser.parse_args(argv)
    root = find_repo_root()
    if args.command == "check":
        from .checks import run_checks

        print("RESULT:", run_checks(root / "course"))
        return 0
    if args.command == "notebooks":
        from .notebooks import run_all

        return run_all(root, out_dir=args.out, groups=args.group)
    if args.command == "rag-cpu":
        from .rag_cpu import run

        print(run(root / "course"))
        return 0
    if args.command == "inventory":
        from .inventory import scan, summarize

        summary = summarize(scan(root / "course"))
        print("Python files:", summary["files"])
        print("Areas:", summary["areas"])
        print("Third-party imports:", len(summary["third_party"]))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())