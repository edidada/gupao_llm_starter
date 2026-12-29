"""RagHop 的 CPU 数值检查（原 scripts/check_rag_cpu.py）。"""
from __future__ import annotations

import runpy
import sys
from pathlib import Path
from unittest.mock import patch

from .paths import course_root


def run(root: Path | None = None) -> str:
    root = Path(root) if root else course_root()
    import numpy as np
    import torch

    module, = root.rglob("RagHop/text2vec.py")
    sys.path.insert(0, str(module.parent))
    with patch("socket.socket.connect", side_effect=AssertionError("Unexpected network I/O")):
        rag = runpy.run_path(str(module))
        tokens = torch.tensor([[[1., 2.], [3., 4.], [99., 99.]],
                               [[4., 5.], [6., 7.], [8., 9.]]])
        mask = torch.tensor([[1, 1, 0], [0, 0, 0]])
        pooled = rag["tv"].mean_pooling((tokens,), mask)
        torch.testing.assert_close(pooled, torch.tensor([[2., 3.], [0., 0.]]))
        vectors = torch.tensor([[1., 0.], [2., 0.], [0., 2.], [-2., 0.]])
        np.testing.assert_allclose(rag["get_sim"](vectors), [1., 0., -1.])
        assert rag["get_sim"](vectors[:1]) == []
    return "RagHop CPU masked pooling and cosine similarity OK"


def main() -> int:
    print(run())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())