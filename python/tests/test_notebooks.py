import json

from gupao_llm_starter.notebooks import counts_of, prepare_cell, run_notebook


def test_prepare_cell_skips_input_and_handles_writefile(tmp_path):
    assert prepare_cell("x = input('?')\nprint(x)", tmp_path)["action"] == "skip"
    plan = prepare_cell("%%writefile demo.txt\nhello\n", tmp_path)
    assert plan["action"] == "writefile"
    assert (tmp_path / "demo.txt").read_text(encoding="utf-8") == "hello\n"
    assert prepare_cell("%matplotlib inline\nprint(1)", tmp_path)["action"] == "run"


def test_run_notebook_captures_last_expression(tmp_path):
    nb = {
        "cells": [{"cell_type": "code", "source": "a = 1 + 1\na"}],
        "metadata": {},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    path = tmp_path / "demo.ipynb"
    path.write_text(json.dumps(nb), encoding="utf-8")
    records = run_notebook(path, tmp_path)
    assert counts_of(records)["ok"] == 1
    assert "2" in records[0]["output"]