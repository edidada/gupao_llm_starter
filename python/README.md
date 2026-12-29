# python

`gupao_llm_starter` 的 Poetry 工程，把仓库的 Python 工具与 `course/` 下全部课程 Python 代码统一管理。

## 布局

- `pyproject.toml`：Poetry 元数据、主依赖与按领域拆分的可选依赖组
- `src/gupao_llm_starter/`：命令行与检查代码
  - `checks.py`：校验课程资料并运行离线 CPU 示例
  - `notebooks.py`：逐个运行基础章节 Notebook 并输出结果
  - `rag_cpu.py`：RagHop 的 CPU 数值检查
  - `inventory.py`：扫描 `course/` 全部 Python 文件与第三方依赖
- `tests/`：pytest 测试

## 常用命令（在 `python/` 目录下）

```bash
poetry install --with dev
poetry run pytest
poetry run gupao-course check
poetry run gupao-course notebooks --out run-results
poetry run gupao-course inventory
```

可选依赖组：`rag`、`langchain`、`agents`、`web`、`retrieval`、`graphdb`、`finetune`，对应 `course/` 课程代码在不同章节用到的第三方库。