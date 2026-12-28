"""Check the course's RagHop math without fetching weights or calling a model."""
import runpy
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

module, = Path("course").rglob("RagHop/text2vec.py")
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
print("RagHop CPU masked pooling and cosine similarity OK")
