from gupao_llm_starter.checks import run_checks
from gupao_llm_starter.paths import find_repo_root


def test_course_checks_pass_on_repo_materials():
    result = run_checks(find_repo_root() / "course")
    assert result["ok"] is True
    assert result["python_files"] >= 98
    assert result["notebooks"] >= 122
    assert result["yaml"] >= 277