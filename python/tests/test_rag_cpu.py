import pytest

from gupao_llm_starter.paths import find_repo_root


def test_rag_cpu_masked_pooling_and_cosine_similarity():
    pytest.importorskip("torch")
    pytest.importorskip("functional")
    from gupao_llm_starter.rag_cpu import run

    assert "OK" in run(find_repo_root() / "course")