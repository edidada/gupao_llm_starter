from gupao_llm_starter.inventory import scan, summarize
from gupao_llm_starter.paths import find_repo_root


def test_inventory_covers_all_course_python_files():
    items = scan(find_repo_root() / "course")
    summary = summarize(items)
    assert summary["files"] >= 98
    assert "archives" in summary["areas"]
    assert "05" in summary["areas"]
    for name in ("numpy", "pandas", "openai", "langgraph", "torch"):
        assert name in summary["third_party"]