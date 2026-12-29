"""兼容入口：实现已迁移到 python/src/gupao_llm_starter/rag_cpu.py。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python" / "src"))

from gupao_llm_starter.rag_cpu import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())