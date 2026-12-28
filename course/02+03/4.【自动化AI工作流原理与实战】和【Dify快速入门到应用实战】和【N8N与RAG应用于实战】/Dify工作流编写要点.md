# 1. 为什么需要工作流？（聚焦 Dify / Coze）

## 1.1 概念与场景定位

* **工作流（Workflow）**：把“多步推理 + 外部数据/工具调用 + 决策分支”用可视化节点连接起来，保证过程**可复用、可观测、可控成本**。
  
  * **Dify**：提供拖拽式 **AI Workflow**，支持多步逻辑、调试与运行历史（Run History）、一键发布为 API/应用。[dify.ai+2legacy-docs.dify.ai+2](https://dify.ai/blog/dify-ai-workflow?utm_source=chatgpt.com)
  
  * **Coze**：提供画布式 **Workflow/Chatflow**（工作流/对话流），可把模型、插件、代码块、知识库检索、触发器等组合起来，并支持实时调试。[Coze+2Coze+2](https://www.coze.com/open/docs/guides/workflow?utm_source=chatgpt.com)

> 适用典型：企业客服质检、合规审查、营销内容流水线、RAG 检索问答、表单/工单自动化、私有知识库问答、报表摘要与通知等。

## 1.2 AI 大模型的“刚需”——为何离不开工作流

1. **可预期与稳定性**
   
   * 单轮 Prompt 往往**不可预测**，在企业流程里需要“先取数→再判断→再生成”，工作流把这些步骤**结构化**，降低波动。
   
   * Dify 的 AI Workflow 就是为“**多步逻辑 + 可预测输出**”设计。[dify.ai](https://dify.ai/blog/dify-ai-workflow?utm_source=chatgpt.com)
   
   * Coze 把节点按顺序执行，**工作流**负责功能序列，**对话流**面向聊天上下文，两者区分明确。[Coze](https://www.coze.com/open/docs/guides/workflow_and_chatflow?utm_source=chatgpt.com)

2. **可观测与可治理（Observability & Governance）**
   
   * 企业需要**运行历史、节点级输入/输出、错误定位**，以便复盘与合规。Dify 支持调试和运行记录；Coze 支持实时调试与节点级可视化。[legacy-docs.dify.ai+1](https://legacy-docs.dify.ai/guides/workflow?utm_source=chatgpt.com)

3. **与业务系统/数据的集成能力**
   
   * 通过节点/插件/API，把**CRM、ERP、数据库、Webhook、知识库**等串起来。Coze 明确提供知识库检索/写入节点与触发器；Dify 支持将工作流发布为 API 供系统对接。[legacy-docs.dify.ai+3Coze+3Coze+3](https://www.coze.com/open/docs/guides/knowledge_node?utm_source=chatgpt.com)

4. **成本与性能的可控**
   
   * 节点化后可针对**召回/重试/缓存/模型选择**做精细化策略（如简单步骤用小模型，复杂生成用大模型），并通过触发器在**定时/事件**场景避免无谓调用。Coze 对触发器与超时有明确约束，利于成本控制。[Coze](https://www.coze.com/docs/guides/task?_lang=en&utm_source=chatgpt.com)

5. **可复用与协作**
   
   * 以“**节点模板 + 子工作流**”沉淀经验（例如把“合规审查”封装为子工作流反复调用）。Coze 支持**工作流节点嵌套/复用**。[Coze](https://www.coze.com/open/docs/guides/workflow_node?utm_source=chatgpt.com)

## 1.3 影响大模型应用效果的三类关键因素（结合 Dify / Coze 实践）

### A. 模型能力（Model Capability）

* **选择适配任务的模型**：如信息抽取用高精指令模型、创作用更强生成模型。Dify 支持**多模型接入与切换/对比**；Coze 在工作流中可把不同模型作为不同节点使用。[dify.ai+1](https://dify.ai/?utm_source=chatgpt.com)

* **推理路径设计**：把“检索→规划→生成→校对”拆为节点，显式控制温度、Top-P、重试与停机条件，提升一致性。Dify 工作流即面向“多步逻辑”。[dify.ai](https://dify.ai/blog/dify-ai-workflow?utm_source=chatgpt.com)

### B. 知识库（Knowledge / RAG）

* **检索质量**决定答案可靠度：在 Coze 可用“知识库检索节点”，并支持在流内**写入/更新**知识库，形成“在线学习/冷启动填充”。[Coze+1](https://www.coze.com/open/docs/guides/knowledge_node?utm_source=chatgpt.com)

* **数据新鲜度与权限**：通过“定时触发器 + 爬取/同步节点 + 写入节点”保持知识库更新，同时遵循数据边界（权限隔离、审计）。[Coze](https://www.coze.com/open/docs/guides/set_trigger_for_app?utm_source=chatgpt.com)

* **RAG 管线可视化**：Dify 把检索、重排、生成放到可视化流程中，便于调参与灰度。[pigsty.io](https://pigsty.io/docs/software/dify/?utm_source=chatgpt.com)

### C. 任务流程规划（Task Orchestration）

* **将业务规则落到节点与分支**：如“命中敏感词→走人工复核→通过后再发布”。

* **子工作流/嵌套**用于复杂场景（审批—合规—发布链条）。Coze 提供**Workflow Node**用于嵌套。[Coze](https://www.coze.com/open/docs/guides/workflow_node?utm_source=chatgpt.com)

* **触发方式**：表单/消息触发、定时触发、Webhook 触发等。Coze 的**触发器**教程明确支持定时触发；对需要 1 分钟内完成的任务有约束，有助于稳定运维。[Coze+1](https://www.coze.com/open/docs/guides/set_trigger_for_app?utm_source=chatgpt.com)

## 1.4 Dify / Coze 能力对照速览（讲义小卡）

* **建模方式**：两者均为**拖拽式可视化**，面向非工程同学也能编排。[dify.ai+1](https://dify.ai/blog/dify-ai-workflow?utm_source=chatgpt.com)

* **调试与运行**：Dify 有**调试 + 运行历史**；Coze 支持**实时调试**与**工作流/对话流**区分。[legacy-docs.dify.ai+1](https://legacy-docs.dify.ai/guides/workflow?utm_source=chatgpt.com)

* **知识库节点**：Coze 原生“检索/写入节点”；Dify 以工作流 + RAG 形态组织检索与生成。[Coze+2Coze+2](https://www.coze.com/open/docs/guides/knowledge_node?utm_source=chatgpt.com)

* **触发器/集成**：Coze 支持定时与应用触发；Dify 支持**发布为 API**，方便嵌入业务系统。[Coze+1](https://www.coze.com/open/docs/guides/set_trigger_for_app?utm_source=chatgpt.com)

## 1.5 企业落地的三类“必须有”收益（用来跟老板/甲方对齐）

1. **稳定 & 合规**：节点透明、可审计、可回放，方便做**合规留痕**与故障定位。[legacy-docs.dify.ai](https://legacy-docs.dify.ai/guides/workflow?utm_source=chatgpt.com)

2. **降本增效**：把“可自动化”的检索、检测、通知交给工作流跑；通过触发器/小模型优先等手段控调用费用。[Coze](https://www.coze.com/docs/guides/task?_lang=en&utm_source=chatgpt.com)

3. **复用 & 规模化**：封装成**子工作流 + API**，不同业务线共享同一“合规检查/知识问答/摘要通知”能力。[Coze+1](https://www.coze.com/open/docs/guides/workflow_node?utm_source=chatgpt.com)



# 2. 初步了解工作流的功能（基于 Dify / Coze）

## 2.a 工作流的基本概念

* **工作流（Workflow）**：把一个任务拆成若干“节点（Node）”，按**边（Edge）**连接，形成**有向图**。每个节点完成一个可复用的动作（检索、调用模型、分支判断、HTTP 请求、写库/发通知等）。

* **上下文（Context / Variables）**：流转在节点之间的结构化数据。可包含：用户问题、检索结果、步骤中间产物、业务对象（如订单/文章/工单）等。
  
  * Dify：在画布右/下方可查看每个节点的输入/输出，变量以 `{{variable}}` 或 `{{ node.output.xxx }}` 绑定。
  
  * Coze：工作流与**对话流**并存；工作流侧重“任务编排”，对话流侧重“多轮聊天状态”。变量在“数据面板/节点面板”中映射。

* **运行（Run）与版本（Version）**：每次触发会生成一个 Run，包含各节点的**入参/出参/耗时/错误**。发布前建议固定版本与模型配置，便于回溯。

* **触发（Trigger）**：启动方式。
  
  * Dify：常见是**API 调用**或由应用前端触发（表单/聊天/HTTP）。
  
  * Coze：支持**应用触发**与**定时触发**（Cron 类），也可在对话中触发子工作流。

* **结束（End）与结果（Output）**：明确最终产出（文本、JSON、富文本、文件链接、状态码等），方便被外部系统消费。

* * *

## 2.b 工作流创建（分别给出“3 分钟上手”流程）

### 在 Dify（AI Workflow）中

1. **创建应用**：新建 → 选择 _Workflow_（而非 Chatflow）。

2. **搭好骨架**：拖入节点并连接（示例：`开始 → 文本预处理 → 检索(知识库) → LLM 生成 → 规则校验 → HTTP 通知 → 结束`）。

3. **配置变量**：
   
   * 全局输入（用户问题、业务ID、文件URL 等）；
   
   * 节点级参数（模型、温度、Top-p、max_tokens、重试、超时等）；
   
   * 映射：`LLM.prompt = 模板({{inputs.query}}, {{retrieval.top_k}})`。

4. **调试与观测**：用“调试/试运行”输入样例，查看每个节点的 I/O、耗时、错误堆栈。

5. **发布与集成**：
   
   * 发布为**API**（给后端/集成平台调用）；
   
   * 或绑定**前端表单/聊天页**；
   
   * 配置**密钥/限流/日志保留**。

### 在 Coze（工作流 / 对话流）

1. **创建 Bot**：进入工作流画布。

2. **放置触发器**：选择**应用触发**或**定时触发**；也可在对话中调用。

3. **堆叠节点**：LLM、知识库检索、工具/插件（Webhook、第三方 API）、代码块、条件分支（If/Case）、循环（For-each）、写入/更新知识库等。

4. **参数映射**：用可视化表单把上游输出字段映射到下游入参（支持 JSON 路径、字符串模板）。

5. **调试与发布**：
   
   * 逐节点调试，观察每步输入/输出；
   
   * 发布为**应用/分享链接**或对外接口（如 Webhook 触发）；
   
   * 设置运行策略（超时、失败重试、告警）。

* * *

## 2.c 工作流节点类型说明（常用节点对照）

> 实际节点名称在不同版本会有微调，这里按**功能范式**归类，培训时对照平台界面即可。

### 核心推理与内容生成

* **LLM / 多模态模型节点（Dify & Coze）**
  
  * 作用：给定 Prompt 与上下文，生成答案/结构化 JSON。
  
  * 关键点：选择模型、温度/Top-p、最大 Token、停止词、输出格式约束（JSON Schema/指令模板）。

### 检索 / 知识库（RAG）

* **检索节点**（Coze 原生；Dify 以“知识库检索/检索模块”体现）
  
  * 作用：从向量库/文档库召回相关段落/文件；可选重排。
  
  * 参数：`top_k`、相似度阈值、过滤条件（标签/权限/时间）、是否返回引用、高亮策略。

* **写入/更新知识库节点（Coze）**
  
  * 作用：工作流运行中把内容落库，实现**在线增量**。

### 逻辑控制

* **条件/分支（If / Switch / Filter）**：基于规则或模型分类结果走不同路径（如“命中敏感→走人工复核”）。

* **循环（For-each / Map）**：对列表逐项处理（如批量文档摘要、逐条发通知）。

* **聚合/汇总（Aggregate / Join）**：把多路结果合并为单一对象。

### 工具与集成

* **HTTP / Webhook / 第三方插件**：
  
  * 作用：读写外部系统（CRM/ERP/工单/存储/搜索/翻译/图片理解等）。
  
  * 参数：方法（GET/POST/PUT/DELETE）、URL、Headers、Query、Body、鉴权、重试/退避、超时。

* **代码块（Script / Function）**：
  
  * 作用：做自定义转换/校验（正则提取、字段重命名、打分、JSON 清洗）。
  
  * 语言：常见为 JS 或 Python（视平台而定）。

* **子工作流 / Workflow 节点**：把一段成熟流程封装复用（如“合规检查子流”）。

### 观测与输出

* **日志/Run 记录**：节点级 I/O、时延、费用估算、错误栈。

* **输出（End / Reply / Return）**：定义对外返回的字段或消息（文本、富文本、JSON、附件链接）。

* * *

## 2.d 工作流输入参数详解（含示例）

> 牢记三层：**全局输入 → 节点入参 → 运行时上下文**。任何一步都要“**明确数据结构**”。

### 1) 全局输入（由触发方提供）

* **业务主键**：`ticket_id` / `doc_id` / `order_no`

* **用户问题或任务说明**：`query` / `instruction`

* **资源句柄**：`file_url` / `knowledge_tag` / `customer_id`

* **运行选项**：`lang='zh-CN'`、`mode='draft'`、`deadline='2025-10-01'`

**示例（API 触发请求体）**：

```json
{
  "query": "请总结这份合同比较关键的条款并做合规检查",
  "doc_id": "DOC_20250923_001",
  "lang": "zh-CN",
  "notify_channel": "wechat:group_abc"
}
```

### 2) 模型类节点入参

* **模型选择**：`model="qwen-32b" / "gpt-4o" / "glm-4"`（按企业可用配额/延迟选择）

* **解码参数**：`temperature`、`top_p`、`max_tokens`、`frequency_penalty`、`presence_penalty`

* **提示词模板**：支持插值与 JSON 约束
  
  * 例：
    
    ```
    系统：你是企业合规模型。 
    用户：{{inputs.query}}
    检索结果：（仅可引用）
    {{retrieval.results | top:5 | join:"\n---\n"}}
    输出请严格遵循JSON：
    {"summary": "...", "risks": [...], "action": "..."}
    ```

* **工具/函数调用开关**：是否允许 Tool/Function、超时与重试。

### 3) 检索节点入参

* `top_k`（召回条数）、`similarity_threshold`、`filters`（标签、部门、时间范围）、`rerank`（是否重排、重排模型/阈值）、`return_fields`（返回字段清单）、`citation`（是否附带来源片段/链接）。

### 4) HTTP / 插件节点入参

* `method`、`url`、`headers`（`Authorization: Bearer ...`）、`query`、`body`（支持 `json`/`form`/`multipart`）、`timeout_ms`、`retry`（`max_attempts`、`backoff`）。

* **输出映射**：`response.status`、`response.json.data` → 供后续节点使用。

### 5) 条件/分支节点入参

* **布尔表达式/脚本**：`risk_score > 0.7 && lang == "zh-CN"`

* **模型分类结果**：`cls.label in ["涉敏", "涉政"]`

* **空值/异常保护**：`retrieval.results.length == 0` → 走“兜底回复/人工复核”。

### 6) 循环/聚合入参

* **输入列表**：`items = retrieval.results`

* **并发与节流**：`batch_size`、`max_parallel`（避免把外部接口打爆）。

* **聚合策略**：`concat` / `dedup` / `vote` / `rank`.

### 7) 运行级控制

* **超时**（整体或节点级）

* **重试**（次数、退避策略）

* **故障处理**：`on_error = continue / fail / fallback_to_X`

* **审计标记**：把 Run-ID、操作者、业务主键写入日志/外部审计库。

### 8) 输出定义（Return/Reply）

* **结构化返回**：统一定义字段，便于前端或下游系统消费。  
    **示例（标准 JSON 出口）**：

```json
{
  "doc_id": "{{inputs.doc_id}}",
  "summary": "{{llm_summary.json.summary}}",
  "risks": "{{risk_check.json.items}}",
  "action": "{{planner.json.next_step}}",
  "trace_id": "{{run.id}}",
  "citations": "{{retrieval.results | map:'source_url'}}"
}
```

* * *

### 讲师提示（落地要点）

* 先把**“数据流图”**画清楚：输入从哪来，经过哪些变换，最终去哪。

* **每个节点只做一件事**（单一职责），复杂逻辑拆成**子工作流**。

* 所有外部调用**必须有超时与重试**；所有分支**必须有兜底**。

* 强制规范**输出 Schema**（尤其做 API 服务时），便于回归与灰度。

* 把“**检索指标**（召回率、命中率、平均段落长度）”和“**生成指标**（一致性、拒绝率、敏感词命中率、平均 Token 成本）”纳入观测板。

# 3. 工作流实战：搭建一个抖音视频文案提取的工作流

## 3.a 工作流程设计（端到端视图）

**目标输入**

* `video_url`（抖音视频链接，或上传的 mp4/m3u8）

* 可选：`need_ocr`、`need_hashtag`、`notify_channel`

**期望输出**

* 可读版摘要（给运营）

* 结构化 JSON（给系统对接）：
  
  ```json
  {
    "title": "...",
    "author": {"name": "...", "id": "..."},
    "captions": ["..."],
    "script": {"hook": "...", "conflict": "...", "resolution": "...", "cta": "..."},
    "key_points": ["..."],
    "hashtags": ["..."],
    "products": ["..."],
    "risk_flags": [{"type": "合规", "detail": "..."}],
    "timecodes": [{"t": 3.2, "text": "..."}],
    "source": {"url": "...", "fetched_at": "..."}
  }
  ```

**标准流程（泳道图文字版）**

1. **输入校验**（Normalize URL / 文件）

2. **拉取元数据**（HTTP：标题、作者、话题，如不可用则占位）

3. **音轨获取**（下载/抽取音频流）

4. **语音转写 ASR**（Whisper/科大讯飞/自建 ASR 服务）

5. **（可选）OCR**：对画面字幕/贴纸文本识别

6. **文本清洗与对齐**（去噪、时间码合并、去重）

7. **LLM 结构化抽取**（提炼文案框架、要点、标签、风险）

8. **（可选）知识库交叉校验**（品牌词库/敏感词）

9. **格式化输出**（JSON + Markdown 摘要 + 引用）

10. **通知/存档**（Webhook/企业微信/钉钉/表格/DB）

* * *

## 3.b 关键节点说明（分别给出 Dify / Coze 配置要点）

### ① 输入与校验

* **Dify**：全局输入定义 `video_url:string`, `need_ocr:boolean=false`。用 **代码节点**（JS）做 URL 规范化与白名单校验（仅允许公司内置下载域名）。

* **Coze**：在**应用触发**中定义参数，并在**条件节点**判断 `video_url` 是否有效，否则走“错误回复/人工复核”。

### ② 拉取视频元数据（HTTP）

* **HTTP 节点**：`GET /meta?url={{video_url}}`（公司侧的元数据服务；返回标题、作者、封面、话题）。

* 重试与超时：`timeout_ms=8000`, `retry.max_attempts=2`。

* 输出映射：`meta.title → ctx.title`，失败则置空。

### ③ 音频抽取 / 下载

* **HTTP/插件节点**：调用内部“音频抽取服务”，返回 `audio_url`。

* 失败分支：若抽取失败 → 通知并结束（降级为仅基于标题/话题的文案分析）。

### ④ ASR（语音转写）

* **方式 A**：HTTP 调用自建 Whisper 服务：`POST /asr`，Body: `{ "audio_url": "...", "lang_hint": "zh" }`

* **方式 B**：平台插件（如 Coze 的第三方语音转写应用或自建插件）。

* 输出：`asr.segments[{start,end,text}]` 与 `asr.text`。

### ⑤ OCR（可选）

* 条件：`need_ocr == true`。

* **HTTP/插件节点**：`POST /ocr`，输入视频关键帧或字幕层；输出 `ocr.texts[]`。

### ⑥ 文本清洗与对齐（代码节点）

* 规则：合并 <1.0s 的碎片、过滤口头语、去重、合并 OCR/ASR。

* 输出：`clean_text`、`timecodes[]`。

### ⑦ LLM 结构化抽取（核心）

* **模型节点**：将 `clean_text + meta` 输入到模板（见 3.c 提示词）。

* 设置：`temperature=0.2`、`top_p=0.9`、`max_tokens` 预估 = 文本长度 × 0.6。

* 产出：严格的 **JSON**（脚本四段式 + 风格要点 + 风险标记）。

### ⑧ 词库校验（知识库/检索节点）

* **敏感词/品牌库**：向量或关键词库。

* 逻辑：命中则在 `risk_flags` 追加记录，并将流转给“人工复核”分支（Webhook 到工单系统）。

### ⑨ 格式化输出（格式化节点/代码节点）

* 生成 **Markdown 摘要**（用于群通知），保留**引用与时间码**；并输出标准 JSON。

### ⑩ 通知/存档（HTTP / Webhook）

* **群通知**：调用企业微信/飞书 Webhook，附上摘要与链接。

* **落库**：`POST /store` 保存 JSON 与原视频指纹（便于追踪）。

* * *

## 3.c 提示词设计与优化（给出可直接用的两套）

### 套装 A：结构化 JSON 抽取（用于模型节点）

**系统指令**

```
你是短视频运营分析助手。请仅输出合法 JSON，不要多余文本。
若信息缺失，用空字符串或空数组。
字段：title, author, captions, script{hook,conflict,resolution,cta}, 
key_points[], hashtags[], products[], risk_flags[{type,detail}], timecodes[].
```

**用户模板**

```
【视频基础信息】
标题: {{meta.title}}
作者: {{meta.author_name}}
话题: {{meta.hashtags | join:", "}}

【逐字稿（已清洗）】
{{clean_text}}

【可用时间码片段】
{{timecodes | json}}

请：
1) 提取“脚本四段式”（hook/conflict/resolution/cta），不少于30字/段；
2) 提炼3-8条 key_points（产品卖点/场景/痛点/梗）；
3) 识别 hashtags（以#开头，3-10个）；
4) 若出现品牌词/敏感词，写入 risk_flags；
5) 输出 captions（可用 asr 段落前3-8句代表性台词）；
6) timecodes 如可用，挑 3-5 个最关键片段。
严格输出 JSON。
```

**JSON 校验提示（可选）**

```
如果你的输出不是合法 JSON，请自动修正并再次仅输出 JSON。
```

### 套装 B：摘要+可读文案（用于群通知）

**系统指令**

```
你是品牌新媒体运营。把 JSON 结果转成人话摘要，风格简洁、要点分行。
```

**用户模板**

```
这是模型上一步的 JSON：
{{extract.json}}

请输出 Markdown：
- 标题/作者
- 脚本四段式每段1-2句
- 3~6条关键要点
- 2~5个可能被用作投放素材的金句（带时间码）
- 风险提示（若无写“无”）
```

### 优化策略

* **Few-shot**：附 1–2 条“示例逐字稿→标准 JSON”的样例对，能显著稳定字段。

* **温度**：抽取类设 0.0–0.3；摘要类 0.5 左右。

* **长度控制**：用“字段最小/最大字数”与“数组元素数量范围”约束。

* **失败重试**：若 JSON 解析失败 → 自动走“修正 JSON”子流程。

* **指令最小集**：避免在同一节点既做抽取又做创作，**一节点一职责**。

* * *

## 3.d 工作流发布（Dify / Coze）

### 在 Dify

1. **调试通过**后，固定模型与参数，保存版本。

2. **发布为 API**：记录 `endpoint`、`api_key`；勾选**请求/响应日志**与**限流策略**。

3. **创建应用前端**（可选）：表单或聊天式页面，用于运营同学自助提交链接。

4. **监控盘**：关注 `平均响应时延/Token 成本/失败率/敏感命中率`；为 ASR/OCR 节点单独设指标。

### 在 Coze

1. **选择触发器**：应用触发（表单）或**定时抓取**（Cron）。

2. **发布与分享**：生成内部访问链接或把 Bot 挂到工作群。

3. **对话流联动**：在对话中输入“分析此视频”，触发子工作流跑完整流程。

4. **运行策略**：设置**超时**（例如 60s）与**失败重试**；对 ASR/OCR 长任务可拆分为前置服务，工作流仅轮询结果。

* * *

## Dify / Coze 画布示例（节点清单速记）

**Dify（自左向右）**  
`Start → 校验&规范化(代码) → 拉取元数据(HTTP) → 音频抽取(HTTP) → ASR(HTTP) → [条件 need_ocr?] → OCR(HTTP) → 文本清洗(代码) → 文案结构抽取(LLM, JSON) → 词库校验(检索/代码) → 摘要生成(LLM) → 输出(格式化) → Webhook通知(HTTP) → End`

**Coze（上到下）**  
`触发器 → 参数校验 → HTTP(元数据) → HTTP(音频) → 插件/HTTP(ASR) → 条件(OCR) → 插件/HTTP(OCR) → 代码(清洗) → 模型(JSON抽取) → 知识库校验 → 模型(摘要) → Webhook → 结束`

* * *

## KPI 与验收清单（上线必备）

* **准确性**：抽取字段缺失率 < 5%；JSON 解析失败率 < 2%。

* **效率**：P50 时延 < 12s（ASR 外包为异步则 < 5s）；

* **成本**：平均 Token 成本 / 次；外部 API 成本 / 次；

* **稳定性**：节点级失败率、重试成功率、告警及时率。

* **合规**：日志留痕完整、来源可追溯、权限控制（仅允许白名单域名/账号）。

# 4. 工作流结合智能体：旅行规划助手

## 4.a 智能体功能介绍与背景说明

### 业务目标

* 输入：出发地/目的地、时间、预算、偏好（亲子/美食/博物馆/徒步…）、出行人数与约束（签证/无红眼航班/每段步行≤2km 等）。

* 输出：**可执行的行程方案**（天-时刻-地点-交通-费用-预订链接/占位符）、备选路线与冲突解释、总预算与风险提示（天气/节假日/闭馆）。

* 形态：
  
  * **智能体（Agent）** 负责“规划与决策”（多轮推理、子任务拆解）。
  
  * **工作流（Workflow）** 负责“**可控的步骤编排 + 外部系统对接 + 观测**”。

### 为什么用“工作流 + 智能体”

* 旅行需求强约束、数据多来源（航班/酒店/POI/天气/开放日），**必须可观测与可复现**；

* 让 Agent 只做“需要推理”的事，其余交给**检索、HTTP、规则、缓存**等节点，降低成本与不确定性；

* 方便把“价格/日程/权限”等**企业规则**固化到节点与分支里。

* * *

## 4.b 工作流创建（端到端设计）

### 一、数据契约（输入 / 输出 Schema）

**输入（全局）**

```json
{
  "from": "Shanghai",
  "to": "Osaka",
  "start_date": "2025-10-02",
  "end_date": "2025-10-06",
  "budget_cny": 12000,
  "people": 2,
  "preferences": ["美食","亲子","避免红眼航班","步行少"],
  "hotel_level": "3-4*",
  "visa": "免签/已办",
  "notify_channel": "wechat://group#travel"
}
```

**输出（标准 JSON）**

```json
{
  "itinerary": [
    {
      "date": "2025-10-02",
      "segments": [
        {"time":"08:00","activity":"浦东T2出发","transport":"航班 MUxxxx","cost":1850,"notes":"直飞，含行李"},
        {"time":"14:30","activity":"入住难波区域酒店","transport":"南海电铁","cost":120},
        {"time":"17:00","activity":"道顿堀美食步行 1.5km","poi":["蟹道乐","一兰"],"cost_est":300}
      ]
    }
  ],
  "total_cost_est": 9800,
  "hotel_candidates": [{"name":"Hotel A","price":520,"link":"..."}],
  "flight_candidates": [{"airline":"MU","depart":"PVG 09:00","arrive":"KIX 12:30","price":1850,"link":"..."}],
  "risks": [{"type":"天气","detail":"10/3 有中雨，建议备雨具"}],
  "closed_days": [{"poi":"大阪市立美术馆","date":"10/4 休馆"}],
  "alternatives": [{"reason":"预算超出","plan":"改住天王寺 3*，每日省￥200"}],
  "trace_id": "{{run.id}}"
}
```

* * *

### 二、流程骨架（泳道图文字版）

1. **参数校验 & 归一化**（代码节点）

2. **检索基础信息**：目的地概览/节假日/热门 POI（知识库/HTTP）

3. **航班查询**（HTTP，设缓存/兜底样例）

4. **酒店查询**（HTTP/插件，设价格上限与区域偏好）

5. **天气与闭馆日**（HTTP + 简单规则）

6. **Agent 规划**（LLM：把上游结果→日程方案；按 Schema 输出 JSON）

7. **规则与预算校验**（代码/条件分支：超预算→回到 Agent 做“降级改良”）

8. **行程格式化**（LLM：把 JSON 转 Markdown/表格）

9. **通知/落库**（Webhook 到企业微信/飞书；保存 JSON 到表格/DB）

10. **结束**（返回 JSON + 可读版）

* * *

### 三、在 Dify 的具体搭建

* **应用类型**：Workflow

* **节点清单**
  
  1. `Start`
  
  2. `参数校验(代码)`：校验日期范围、预算>0、end>start
  
  3. `目的地知识(检索/HTTP)`：从公司知识库/开源城市百科取“区域&交通&热门POI&餐饮时段”
  
  4. `航班查询(HTTP)`：`GET /flights?from={{from}}&to={{to}}&date={{start_date}}`（带 `timeout=6s`、`retry=2`）
  
  5. `酒店查询(HTTP)`：加入 `price_lte`、`district_in`（偏好区域白名单）
  
  6. `天气(HTTP)` + `闭馆日(HTTP)`
  
  7. `规划(LLM)`：**结构化 JSON 抽取提示词**（见 4.c）
  
  8. `预算/规则校验(代码)`：超出阈值 10% → `回退到“规划(LLM)”` 的**改良分支**
  
  9. `格式化(LLM)`：把 JSON → Markdown
  
  10. `通知(Webhook)`：发送到 `{{notify_channel}}`
  
  11. `End`（输出 JSON + Markdown）

* **发布**：以 **API** 形式发布；前端用一个表单页面收集参数；开启运行日志与限流。

* * *

### 四、在 Coze 的具体搭建

* **触发器**：应用触发（表单）或对话触发（用户：“帮我 10.2~10.6 从上海去大阪”）

* **工作流画布**：
  
  * `参数校验` → `HTTP:目的地知识` → `HTTP:航班` → `HTTP:酒店` → `HTTP:天气/闭馆` → `模型:规划(JSON)` → `条件:超预算?`（是→`模型:改良`；否→下一步） → `模型:格式化` → `Webhook:通知` → `结束`

* **对话流联动**：在对话中识别意图与槽位（from/to/date/budget…），把槽位值传给“旅行工作流”运行。

* * *

## 4.c 关键节点说明（含可直接用的提示词）

### ① 参数校验 & 归一化（代码/规则）

* 检查 `end_date - start_date` 天数在 [1, 14]；预算≥人均最低线（如 ￥300/天/人）；

* 归一化：中文城市映射 IATA 码、日期统一 `YYYY-MM-DD`；

* 失败分支：返回**友好报错 + 可选值建议**。

### ② 航班 & 酒店查询（HTTP/插件）

* **节流与缓存**：对相同参数 12 小时内命中缓存，减少外部调用费；

* **容错**：当外部 API 失败或超时 → 使用**样例数据**兜底（标记 `is_mock=true`）。

* **字段清洗**：统一币种（CNY），字段名规范化（`depart_time/arrive_time/price`）。

### ③ 目的地知识（知识库/HTTP）

* 维护**POI 向量库**与**本地城市常识**（必看景点、交通卡、餐饮峰值、免税购物）；

* 输出字段：`poi_candidates[]`、`districts[]`、`tips[]`（如“周一多数美术馆闭馆”）。

### ④ Agent 规划（LLM）——**JSON 结构化提示词（Dify/Coze 共用）**

**系统指令**

```
你是一名旅行规划智能体。只输出合法 JSON，遵循给定 Schema。
约束：考虑航班/酒店候选、天气、闭馆日、预算与偏好，生成可执行日程。
若某信息缺失，用空字符串或空数组，但不可虚构。
```

**用户模板**

```
【参数】
from={{from}}, to={{to}}, start={{start_date}}, end={{end_date}},
people={{people}}, budget_cny={{budget_cny}},
preferences={{preferences | join:", "}}, hotel_level={{hotel_level}}

【候选航班】（JSON）
{{flights | json}}

【候选酒店】（JSON）
{{hotels | json}}

【目的地知识】（JSON）
{{dest_knowledge | json}}

【天气/闭馆】（JSON）
{{weather | json}}
{{closed_days | json}}

请按以下 Schema 严格输出 JSON（不要多余文本）：
{{SCHEMA_ITINERARY_JSON}}
```

### ⑤ 改良分支（当超预算/过度步行/红眼航班被禁止）

**追加指令**

```
上一步方案违反以下约束：{{violations | join("; ")}}
请保持目的地与日期不变，按优先级{预算>偏好>步行距离}最小修改：
- 替换更低价航班/酒店，保持每天3-5个活动；
- 距离控制：地铁/公交优先，单段步行≤2km；
- 输出完整 JSON。
```

### ⑥ 格式化输出（给群通知/邮件）

**系统指令**

```
把行程 JSON 转换为 Markdown，包含：
- 每天日程表（时间-地点-交通-人均花费）
- 总费用/人均、关键风险、需要预约的地点
- 可点击链接（若有）
语气简洁专业，适合发群。
```

### ⑦ 通知 / 落库（Webhook/HTTP）

* **消息体**：Markdown 文案 + JSON 附件链接；

* **失败重试**：`max_attempts=3`，指数退避；

* **审计**：记录 `trace_id`、用户、时间、成本（Token/外部API）。



# 5. 自定义插件提高工作流的灵活度

## 5.a 为什么需要自定义插件？

> 目标：把“你公司特有的数据/业务规则/工具”变成**可复用节点**，让运营或业务人员无需写代码就能在画布里使用。

**典型动因**

1. **对接内部业务系统**
   
   * CRM/ERP/工单/库存/结算、风控/审批、私有知识库、数据中台、数据湖（Hive/Lakehouse）等。

2. **统一封装第三方 API**
   
   * 机票/酒店、支付、地图、OCR/ASR、翻译、图像理解、搜索、电商平台等，把鉴权/签名/限流/重试内置。

3. **沉淀企业规则**
   
   * 合规检测、品牌词/黑白名单、报表口径校验、成本与阈值策略、幂等与审计。

4. **降本增效**
   
   * 把复杂调用做成**一个节点**（串 3~5 个 HTTP 的“复合操作”），并加入缓存/熔断，显著降低成本波动。

5. **安全与治理**
   
   * 把密钥/签名留在插件服务端，画布侧只见到“参数”，避免把密钥散落在提示词或节点里；便于日志与审计统一托管。

> 一句话：**用插件把“公司能力”变成“拖拽节点”。**

* * *

## 5.b 自定义插件开发流程（Dify / Coze 通用思路）

### 0）设计：能力边界 & 权限

* **一个插件只做一件清晰的事**（单一职责），可暴露多个动作（actions）。

* 明确**输入/输出 Schema**、超时、重试、速率、鉴权方式与错误码；

* 定义**幂等策略**（例如要求调用方传 `request_id` 以便服务端去重）。

### 1）规范契约：OpenAPI/Manifest

* **动作（Action）**：每个可调用的功能就是一个 HTTP 端点。

* **参数**：类型、是否必填、默认值、取值范围、示例。

* **响应**：成功/失败结构（统一错误码、错误信息、可定位的 trace_id）。

* **安全**：支持 `Bearer`/`HMAC`/`OAuth2`/IP 白名单；建议**服务端持密钥**。

**OpenAPI 片段示例（YAML）**

```yaml
openapi: 3.0.3
info:
  title: Enterprise WeCom Notifier
  version: 1.0.0
servers:
  - url: https://api.acme.com/ai/plugins/wecom
paths:
  /sendMessage:
    post:
      summary: Send markdown message to WeCom group via webhook
      security:
        - ApiKeyAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [webhook_key, title, markdown]
              properties:
                webhook_key: { type: string, description: "Server-side stored key alias or token id" }
                title: { type: string, maxLength: 60 }
                markdown: { type: string, maxLength: 4000 }
                at: { type: array, items: { type: string }, description: "mobiles/userids" }
      responses:
        "200":
          description: ok
          content:
            application/json:
              schema:
                type: object
                required: [ok, msg_id]
                properties:
                  ok: { type: boolean }
                  msg_id: { type: string }
                  cost_ms: { type: integer }
        "400": { description: invalid params }
        "401": { description: unauthorized }
        "429": { description: rate limited }
        "500": { description: server error }
components:
  securitySchemes:
    ApiKeyAuth:
      type: http
      scheme: bearer
```

### 2）服务实现（后端）

* 语言任选（Node/TS、Python、Go）。

* **必备**：鉴权、输入校验、超时、重试、回退、速率限制、日志与指标。

* **返回**：固定结构 + `trace_id`。

* **建议**：实现**健康检查** `/healthz`、**状态页** `/metrics`（Prometheus）。

**极简 Node.js（Express）示例**

```js
import express from "express";
import fetch from "node-fetch";
const app = express(); app.use(express.json());

app.post("/sendMessage", async (req, res) => {
  const { webhook_key, title, markdown, at = [] } = req.body || {};
  if (!webhook_key || !title || !markdown) return res.status(400).json({ ok:false, error:"MISSING_PARAMS" });
  const url = process.env.WECOM_WEBHOOK_BASE + webhook_key; // 服务端保存 base+key
  const payload = { msgtype:"markdown", markdown:{ content: `**${title}**\n${markdown}\n${at.map(x=>`<@${x}>`).join(" ")}` } };
  const t0 = Date.now();
  const r = await fetch(url, { method:"POST", body: JSON.stringify(payload), headers:{ "Content-Type":"application/json" } });
  const j = await r.json().catch(()=>({}));
  if (j.errcode === 0) return res.json({ ok:true, msg_id: j.msgid || "", cost_ms: Date.now()-t0 });
  return res.status(502).json({ ok:false, error:"WECOM_ERROR", detail:j, cost_ms: Date.now()-t0 });
});

app.get("/healthz", (_req, res)=>res.send("ok"));
app.listen(process.env.PORT || 8080);
```

### 3）接入平台（Dify / Coze）

* **Dify**
  
  * 方式 1：把 OpenAPI 导入为**工具/插件**（平台支持的“HTTP 工具”或“自定义工具”能力）。
  
  * 方式 2：无插件市场时，用**HTTP 节点**直接调用你的服务（把动作封装为子工作流）。
  
  * 参数映射：将工作流变量映射到 `requestBody`；将响应 JSON 字段映射到下游节点。

* **Coze**
  
  * 在“插件/工具”里注册你的 **OpenAPI/Manifest**；或用**自定义应用**包装 HTTP 调用。
  
  * 在**工作流节点**选择你的插件动作；设置**超时/重试/错误分支**。
  
  * 对话流中也可把插件暴露为技能，由意图/槽位触发。

### 4）测试与上架

* 用**契约测试**（根据 OpenAPI 自动生成测试）；

* 压测（QPS、P95 时延、失败注入）；

* 演示样例（request/response）与**限额**（QPS/每日次数）。

### 5）运维与安全

* **密钥管理**：KMS/环境变量/密钥库，严禁在画布里明文；

* **权限**：每个调用方分配独立 token，便于审计与吊销；

* **可观测**：日志、指标、告警（失败率>阈值、外部 API 超时、速率被限）；

* **版本**：`v1/v2` 路径并行，灰度发布；

* **合规**：PII/敏感数据脱敏与最小化传输。

* * *

## 5.c 实战案例：创建 “企业微信通知” 插件

**功能**  
工作流执行完成后，自动把结果以 Markdown 形式发送到指定企业微信群（或机器人）。

**输入参数**

* `webhook_key`：服务端存储的机器人 key 或别名（前端不暴露真实 key）。

* `title`：消息标题（≤60 字）。

* `markdown`：内容（≤4000 字，支持 `- 列表`、超链接、加粗）。

* `at`（可选）：需要 @ 的手机号/用户ID 列表。

**输出**

```json
{ "ok": true, "msg_id": "2025-09-23-xxxx", "cost_ms": 187 }
```

**错误码约定**

* `MISSING_PARAMS`：必填缺失

* `UNAUTHORIZED`：鉴权失败

* `RATE_LIMITED`：超过频率

* `WECOM_ERROR`：企业微信返回非 0

* `TIMEOUT`：下游超时（>5s）

* `RETRYING`：内部已重试（最多 3 次）

**幂等**

* 允许传 `request_id`；服务端对同一 `request_id` 5 分钟内只发送一次。

**速率/配额**

* 每群每分钟 ≤ 20 条；每 Bot 每分钟 ≤ 60 条；超限 `429` 并返回 `retry_after_ms`。

**审计**

* 记录调用方、目标群（别名）、耗时、正文长度、trace_id；

* 加密存储正文摘要（前 50 字）用于排障，不全量存储内容。

* * *

## 5.d 插件调用与工作流集成（课堂实操模板）

### 在 Dify 的工作流里

1. 在末尾添加 **“通知（WeCom）”** 节点（HTTP/自定义工具）。

2. 参数映射
   
   * `webhook_key = secrets.WECOM_KEY_ALIAS`（存放在密钥仓）
   
   * `title = "短视频文案抽取完成"`
   
   * `markdown = format_markdown({{summary_md}}, {{metrics}}, {{trace_id}})`
   
   * `at = ["13800000000"]`

3. 分支：若返回 `ok=false` → 进入**重试节点**（退避 1s/2s/4s）；仍失败 → 走**告警**（邮件/短信）。

4. 在 **Run 面板**核对响应、耗时、失败率；将 `msg_id` 回写到本次 Run 的自定义字段。

### 在 Coze 的工作流里

1. 拖入 **插件节点** → 选择 “WeCom Notifier / sendMessage”。

2. 绑定输入：对话槽位/上游节点变量 → `title/markdown`；

3. 设置策略：`timeout=3s`、`retry=2`、失败时发**降级短消息**；

4. 发布应用或挂到**对话流**，让用户输入“把这个计划发群”。


