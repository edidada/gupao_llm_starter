# 网盘源码与运行范围

[课程视频](course-videos.md) · [Notebook 主题索引](notebooks.md) · [Actions 记录](https://github.com/edidada/gupao_llm_starter/actions/workflows/course.yml)

## 源码位置

按网盘“咕泡第五期课件资料”的章节号缩短首层目录。直接下载的源码与解包项目分开保存。同名但路径不同的课件可能是不同版本。

| 目录 | 主要内容 |
|---|---|
| [02+03](../course/02+03/) | RAG、RagHop、软件工程助手、A2A、Dify 工作流和接口示例 |
| [05](../course/05/) | ChatBI、LangGraph、MCP、金融助手、检索器、引导式对话 |
| [06](../course/06/) | 微调数据、白盒蒸馏、Ollama、vLLM、SGLang |
| [10](../course/10/) · [11](../course/11/) | Python 基础、Seaborn 等 |
| [12](../course/12/) | LangChain、LangGraph、RAG、Skip-gram |
| [14](../course/14/) | 答疑配套文件 |
| [archives](../course/archives/) | 从 ZIP、7z、RAR 提取的 Python、NumPy、Pandas、Matplotlib、多模态、RAG、智能体、PHP 和 Incident_all 前后端项目 |

- 共 98 个 Python 文件、19 个 PHP 文件和 122 个 Notebook（含 23 个检查点）。保留检查点是因为部分代码与主文件不同。嵌套 Pandas ZIP 的代码已在外层展开，两个 eogee-chat 压缩包内容相同，只保留一份。
- 两个空配置 `.env` 和两个公开证书 `certificate.pem` 按原件保留。代码和工作流中发现的疑似密钥、密码、Cookie 等改为 `REDACTED`。使用自己的配置，避免提交真实凭据。
- `langGraph_code.py` 中原本位于模块顶层的异步循环已移入 `stream_dialogue()`，通过主程序入口调用。原讲义中仍有顺序执行的交互代码、机器专用路径与外部服务依赖。
- 未收录视频、整包、安装器、Neo4j/JDK 发行包、node_modules、IDE 缓存等。仅保留部分配套数据，Pandas 的 `game_logs.csv` 超过 100 MiB，需从本地 Pandas 压缩包读取。

Ollama 的 [Modulefile](../course/06/【大模型高效部署与应用】资料/ollama相关代码/Modulefile) 沿用原文件名，基于 qwen3:0.6b。

## GPU 与服务依赖

| 代码入口 | 硬件与验证条件 |
|---|---|
| [白盒蒸馏训练](../course/06/【模型蒸馏原理与实战】资料/White_box_Distillation/train.py) | **原代码要求 CUDA**。学生和教师模型都调用 `.cuda()`。需要 CUDA 版 PyTorch、本地模型、适配器和训练数据。显存需求未测。 |
| [蒸馏推理](../course/06/【模型蒸馏原理与实战】资料/White_box_Distillation/inference.py) | 使用 `device_map="auto"`，应按模型与可用内存核对设备分配。未验证纯 CPU 推理。 |
| [SGLang](../course/06/【大模型高效部署与应用】资料/SGlang相关代码/) · [vLLM](../course/06/【大模型高效部署与应用】资料/vllm相关代码/) | 课程本地部署建议准备 GPU 与模型权重。SGLang 笔记包含启动服务示例。vLLM 示例及 FastAPI 客户端需要可访问的推理服务，客户端本身可在 CPU 运行。 |
| [多模态](../course/archives/多模态实战/) | 图文检索示例按 CUDA 可用性选择 GPU 或 CPU。CLIP 示例还需模型与数据。 |
| [LangChain 软件工程助手](../course/02+03/) 下的 `kg_construct.py` | 检查 CUDA 是否可用，使用自动设备分配。图数据库和模型需另备。 |
| [Skip-gram](../course/12/RAG资料包/从中间向两边skip_gram.ipynb) | 显式选择 CPU。含深度学习依赖，未纳入训练测试。 |

## GitHub Actions

[工作流](../.github/workflows/course.yml)使用 Ubuntu CPU runner，支持推送、拉取请求和手动触发。通过 `gh run list --workflow course.yml` 找到运行编号，用 `gh run view <编号> --log` 查看日志。

- 编译全部 Python，检查全部 PHP 语法并运行登出脚本。读取所有 Notebook 的 JSON 和单元结构，解析 YAML。18 个扩展名为 yml 的下载件实际是 HTML，单独报告，无法作为工作流导入。
- [CPU 测试](../python/src/gupao_llm_starter/checks.py)运行前缀树排序和未命中查询、Python 循环、NumPy 排序、LangGraph 条件分支和并行汇合。跳过安装命令和在线绘图。股票示例仅抽取原移动平均函数，用原工作簿与 NumPy 卷积对照，避免模块顶层的绝对路径与其他副作用。
- [RagHop CPU 测试](../python/src/gupao_llm_starter/rag_cpu.py)导入原始 text2vec.py，阻止网络连接，使用 PyTorch CPU 验证填充掩码、全空输入、余弦相似度和单向量边界。未测试模型加载与嵌入接口。
- [ci-python](../.github/workflows/ci-python.yml)按 `llm_infra_my` 的 Python 工作流方式，用 Poetry 安装 [python/](../python/) 工程依赖并运行 pytest、课程校验与 Notebook 运行；脚本 `scripts/check_course.py`、`scripts/check_rag_cpu.py` 保留为兼容入口。
- 对 Incident_all 的 Vue 前端安装锁定依赖、构建并通过本地 HTTP 请求检查首页。未连接 Neo4j 后端或进行浏览器交互测试。
- CI 不启动付费 API、外部数据库、Dify 平台、交互式服务或 GPU 训练。编译与结构检查通过不能证明这些项目端到端可用。
