

# 第一部分：什么是 MCP 以及为什么需要 MCP

## a. 从 Function Calling 到 MCP 的发展

在大型语言模型 (Large Language Models, LLM) 的应用演进过程中，我们可以梳理以下几个关键阶段：

1. **纯训练+推理阶段**  
    最初，大型语言模型主要依赖模型本身的训练数据（预训练＋微调）来处理用户输入、生成文本。模型“孤立”运行，无法或很难访问外部工具、数据源或实时环境。  
    这种方式的限制在于：训练数据有“固化性”、时效性较差，无法灵活访问企业内部数据、API、文件系统等。

2. **Function Calling／插件机制阶段**  
    为了解决模型不能访问外部功能的问题，很多服务商推出了 “函数调用”（Function Calling） 或 “插件（Plugin）” 机制。例如，当模型需要调用外部 API、查数据库、执行某个操作时，通过模型生成特定格式的 “调用请求” 给插件／函数接口，再接收结果。  
    虽然这一方式解决了模型访问外部系统的问题，但每一类数据源、每一种工具通常都需要开发者手动为模型定制对应的连接器。也就是：模型 <-> 工具／数据源之间的集成随着系统增加，呈现 N×M 的组合爆炸（N 种模型 × M 种工具）的问题。

3. **标准化协议阶段：MCP 出现**  
    为了进一步提高效率、降低集成成本、增强可扩展性，出现了 MCP（Model Context Protocol）。MCP 是由 Anthropic 在 2024 年11 月推出的一个开放标准，用于规范 LLM 与外部数据源/工具之间的接口。 [anthropic.com+2humanloop.com+2](https://www.anthropic.com/news/model-context-protocol?utm_source=chatgpt.com)  
    MCP 的目标是：不再为每一种模型–每一种工具／数据源都写一套定制逻辑，而是提供一个统一沟通协议（类似“USB-C口”对设备的抽象比喻）——模型端做 MCP 客户端（Client），数据／工具端做 MCP 服务器（Server），通过标准化的消息／资源／工具描述，实现“模型接入数据／工具”的通用方式。 [ibm.com+1](https://www.ibm.com/think/topics/model-context-protocol?utm_source=chatgpt.com)  
    因此，从 Function Calling 到 MCP，体现的是：从“模型调用一堆各自的接口” → “模型接入一个统一协议，各类数据工具通过协议暴露能力” 的演进。

## b. MCP 的基本概念和组成

下面列出 MCP 的一些基本概念和组成要素：

* **协议 (Protocol)**：MCP 是一个开放、标准化的协议。它定义了客户端（模型或模型应用）与服务端（数据源 / 工具）之间消息格式、通信流程、功能发现、能力协商等。 [Descope+1](https://www.descope.com/learn/post/mcp?utm_source=chatgpt.com)

* **MCP 客户端 (Client)**：在体系中，模型所在的应用（例如 LLM 代理、智能助理）通常充当 MCP 客户端。客户端负责：向 MCP 服务器发起请求（如获取数据、执行工具、调用函数）、接收并处理返回内容。 [deepset.ai+1](https://www.deepset.ai/blog/understanding-the-model-context-protocol-mcp?utm_source=chatgpt.com)

* **MCP 服务器 (Server)**：负责暴露外部数据源、工具、资源给客户端。服务器实现了 MCP 协议所定义的接口（例如 “列出可用工具/资源” 、 “执行工具” 、 “传回数据” 等），并与实际的数据库、文件系统、API、浏览器自动化等后台系统对接。 [anthropic.com+1](https://www.anthropic.com/news/model-context-protocol?utm_source=chatgpt.com)

* **资源 (Resources)、工具 (Tools)、提示/模板 (Prompts/Workflows)**：MCP 服务器通常将其能力以“资源”“工具”“提示”等形式向客户端暴露。资源可能是知识库、文件、数据库视图等；工具可能是执行某个函数、脚本、API；提示/模板可能是已定义好的工作流或操作提示。 [stytch.com+1](https://stytch.com/blog/model-context-protocol-introduction/?utm_source=chatgpt.com)

* **能力协商 (Capability Negotiation) / 发现 (Discovery)**：客户端启动后，可以与服务器协商、发现其支持的功能（如哪些工具可用、参数怎么传、结果结构如何）。这样客户端无需事先硬编码每一种工具。 [apideck.com](https://www.apideck.com/blog/a-primer-on-the-model-context-protocol?utm_source=chatgpt.com)

* **标准化消息格式与通信机制**：MCP 支持通过 JSON-RPC 等通信方式，规定了消息结构、错误处理、流控、状态管理等。 [维基百科](https://en.wikipedia.org/wiki/Model_Context_Protocol?utm_source=chatgpt.com)

* **开放生态与 SDK**：MCP 提供了官方规格、SDK、参考实现（server 插件、connectors）等，开发者可以快速构建 MCP 服务器或客户端。 [anthropic.com+1](https://www.anthropic.com/news/model-context-protocol?utm_source=chatgpt.com)

## c. MCP 的核心能力

基于以上组成，MCP 为大模型应用带来了以下几个**核心能力**：

1. **统一接入接口**：模型应用只需遵循 MCP 协议，就能接入各种数据源／工具，而无需为每种工具都写专门的集成逻辑。

2. **动态工具／数据发现**：客户端可以在运行时发现服务器所提供的资源与工具，从而灵活选择最合适的资源或工具来完成任务。

3. **增强模型上下文能力**：通过 MCP，模型可以即时获得来自企业内部知识库、文件系统、数据库、API 调用结果等外部信息，使得回答或操作不再局限于训练数据，而更贴近真实业务场景。 [deepset.ai+1](https://www.deepset.ai/blog/understanding-the-model-context-protocol-mcp?utm_source=chatgpt.com)

4. **多工具协作支持**：模型可以通过 MCP 控制多个工具／资源，以实现复杂流程（例如：先检索文档、再执行计算、再写回结果）——这种 Agent 式、多步执行流程得以简化。 [zencoder.ai+1](https://zencoder.ai/blog/model-context-protocol?utm_source=chatgpt.com)

5. **可扩展性与维护性提升**：通过协议化、模块化的方式，系统变得更容易扩展（新增工具／数据源）和维护（统一接口）。

6. **安全与治理潜力**：虽然当前仍在发展中，但 MCP 提供一个清晰的 “模型-工具” 接入边界，有利于治理、权限控制、审计。 [protectai.com](https://protectai.com/blog/mcp-security-101?utm_source=chatgpt.com)

## d. MCP 的典型应用场景

下面举一些 MCP 在实际或潜在中的典型应用场景，贴合你培训中“企业/大模型落地”的需求：

* **企业知识库问答**：企业内部将文档、业务系统、CRM、ERP 数据通过 MCP 服务器暴露，模型通过 MCP 访问这些数据，能够基于最新业务数据进行问答、生成报告、辅助决策。

* **软件开发辅助**：例如在 IDE 或代码编辑器中，模型作为编程助手，通过 MCP 访问代码仓库、文档、Issue／PR 信息、API 说明等。这样模型能给出更精准的代码建议、错误修复、重构方案。

* **流程自动化 Agent**：模型通过 MCP 调用多个工具（如数据库查询、文件生成、邮件发送、外部 API 调用），完成多步任务。例如：财报数据拉取→分析→生成幻灯片→发送给相关人员。

* **制造/工业场景**：模型可访问 MCP 服务器连接设备数据、质量监测系统、供应链管理系统，使大模型应用于质量管理、故障预测、生产流程优化。你提到的 “质量管理、品质提升中的大模型应用” 即可参考此类。

* **金融/信贷场景**：模型通过 MCP 接入信贷系统、报表数据库、外部征信 API、内部投诉数据（你做爬虫的黑猫网站数据也可以向 MCP 服务器暴露），实现问答式监控、报表分析、异常预警。

* **多模态系统中的上下文增强**：例如视觉／影像＋文本系统，模型通过 MCP 访问影像标签、传感器数据、检测结果，再结合大模型生成报告或执行操作。
  
  

# a. 从 Function Calling 到 MCP：用最短代码看差异

### ① 传统 Function Calling（单接口、紧耦合）

> 要点：给 LLM 一个**固定函数清单**，模型挑一个函数，返回参数，应用层去**手动对接**后端 API。

```python
# 示例：OpenAI/DeepSeek 风格的 Function Calling（简化版）
tools = [
  {
    "type": "function",
    "function": {
      "name": "query_order",
      "description": "按订单号查询订单",
      "parameters": {
        "type": "object",
        "properties": {"order_id": {"type": "string"}},
        "required": ["order_id"]
      }
    }
  }
]

user_msg = "帮我查一下订单 2025-0001 的状态"

# LLM可能返回的函数调用意图（伪）
llm_output = {
  "tool_calls": [{
    "name": "query_order",
    "arguments": {"order_id": "2025-0001"}
  }]
}

# 应用层“自己”去打后端API
def query_order(order_id: str):
    # 这里写死调用哪个URL、哪个鉴权、怎么转结果
    return http_get(f"https://api.company.com/orders/{order_id}")

result = query_order(**llm_output["tool_calls"][0]["arguments"])
```

**问题痛点**

* 每接一个新系统/工具，都要**手工写新函数**，还要**维护**参数、鉴权、错误处理。

* 如果换模型、换供应商，**函数规范不通用**，要重复集成。

* * *

### ② MCP（统一协议、解耦）

> 要点：**工具/数据端**实现一个**MCP Server**统一暴露能力；模型应用是**MCP Client**，通过协议**发现能力并调用**，不再为每个工具写硬集成。

```python
# pip install mcp  （若使用官方SDK；课堂讲义可标“准可运行”）
from mcp import Server, tool, resource

server = Server(name="order-center")

@resource(path="/orders/{order_id}")
def order_resource(order_id: str):
    """把订单数据当作'资源'暴露出去"""
    return http_get(f"https://api.company.com/orders/{order_id}")

@tool(name="update_order_status", desc="更新订单状态")
def update_order_status(order_id: str, status: str):
    return http_post("https://api.company.com/orders/update", json={
        "order_id": order_id, "status": status
    })

if __name__ == "__main__":
    # 以JSON-RPC或WebSocket暴露：mcp://127.0.0.1:8930
    server.serve()
```

```python
# MCP Client（模型侧应用）
from mcp import Client

client = Client("mcp://127.0.0.1:8930")
client.connect()

# 1) 发现能力
cap = client.list_tools_and_resources()
# -> ["resource:/orders/{order_id}", "tool:update_order_status", ...]

# 2) 模型决定：先读资源，再调用工具
order = client.get_resource("/orders/2025-0001")
if order["status"] == "CREATED":
    client.call_tool("update_order_status", {"order_id":"2025-0001", "status":"CONFIRMED"})
```

**小结对比**

| 维度   | Function Calling | MCP                          |
| ---- | ---------------- | ---------------------------- |
| 接入方式 | 为每个API写函数        | 统一协议暴露“资源/工具”                |
| 发现能力 | 静态函数清单           | **动态发现**Server暴露的能力          |
| 可维护性 | 新系统=新函数=新集成      | 新系统=新MCP Server（Client零改或少改） |
| 跨模型  | 各家格式不完全一致        | **协议层复用**，更易跨模型              |

* * *

## b. MCP 的基本概念和组成（用“最小服务”演示）

### 一个最小可运行的 MCP Server（展示**资源/工具**）

```python
# mini_mcp_server.py
from mcp import Server, resource, tool

db = {
  "employees": [
    {"id": 1, "name": "Alice", "dept": "Sales"},
    {"id": 2, "name": "Bob", "dept": "R&D"},
  ]
}

server = Server(name="hr-knowledge")

@resource(path="/employees")
def list_employees():
    return db["employees"]

@resource(path="/employees/{emp_id}")
def get_employee(emp_id: int):
    return next((x for x in db["employees"] if x["id"] == int(emp_id)), None)

@tool(name="add_employee", desc="新增员工")
def add_employee(name: str, dept: str):
    new = {"id": len(db["employees"])+1, "name": name, "dept": dept}
    db["employees"].append(new)
    return {"ok": True, "employee": new}

if __name__ == "__main__":
    # 默认以JSON-RPC over stdio或TCP暴露（视SDK实现）
    server.serve()
```

### 一个最小可运行的 MCP Client（展示**能力发现与调用**）

```python
# mini_mcp_client.py
from mcp import Client

cli = Client("mcp://localhost:8930")
cli.connect()

# A. 能力发现
print(cli.list_tools_and_resources())
# -> e.g. ["resource:/employees", "resource:/employees/{emp_id}", "tool:add_employee"]

# B. 取资源
print(cli.get_resource("/employees"))

# C. 调工具
print(cli.call_tool("add_employee", {"name":"Carol","dept":"Finance"}))
```

### “概念→代码”的一眼图

```
┌─────────────┐        MCP 协议         ┌──────────────┐
│  MCP Client │ <──────────────────────> │  MCP Server  │
│（模型应用） │                         │（对接后端）  │
└─────┬──────┘                          └─────┬────────┘
      │ 发现能力 list_tools/resources         │ 暴露：资源/工具/提示
      │ 获取资源 get_resource(...)            │ 连接 DB/API/FS/脚本
      │ 调用工具 call_tool(...)               │ 权限/鉴权/审计（可扩展）
```

* * *

## c. MCP 的核心能力（用“多步自动化”小流程演示）

**任务**：从 CRM 拉本周订单 → 计算 GMV → 回写日报 → 发一封通知邮件。  
**亮点**：不用给每个系统写死函数；Server 侧统一暴露，Client 动态发现与调用。

```python
# crm_report_agent.py
from mcp import Client
from datetime import date

cli = Client("mcp://localhost:9400")  # 这个Server聚合了CRM/文档/邮件三个后端
cli.connect()

# 1) 发现有哪些工具/资源
cap = cli.list_tools_and_resources()

# 2) 读CRM资源（统一当资源暴露）
orders = cli.get_resource(f"/crm/orders?from={date.today()}&range=7d")
gmv = sum(o["amount"] for o in orders)

# 3) 在文档服务里生成日报（以工具形式暴露）
doc_res = cli.call_tool("docs.create", {
    "title": f"周报-{date.today()}",
    "content": f"本周订单 {len(orders)} 笔，GMV = {gmv:.2f} 元"
})

# 4) 发邮件通知（也是一个工具）
cli.call_tool("mail.send", {
    "to": ["ops@company.com"],
    "subject": "自动周报已生成",
    "body": f"请查收：{doc_res['url']}"
})
```

**核心能力如何在代码里体现：**

* **统一接入**：`Client("mcp://...")` 对接一个Server，背后可以接N个系统。

* **动态发现**：`list_tools_and_resources()` 让应用**运行时**知道“我能用什么”。

* **多工具协作**：先取资源，再调多个工具（docs、mail）。

* **可治理**：Server是边界点，最适合做鉴权、审计、配额。

* * *

## d. MCP 的典型应用场景（每个场景给一个“可抄代码块”）

### 1) 企业知识库问答（把知识当“资源”暴露）

```python
# server: 将FAQ/政策PDF向量库暴露成资源
@resource(path="/kb/search")
def kb_search(q: str, topk: int = 5):
    return vector_search(index="policy", query=q, topk=topk)

# client: LLM拿到检索结果，再生成回答
hits = cli.get_resource("/kb/search?q=年假多少天&topk=3")
answer = llm.generate(context=hits, question="我们公司年假怎么计算？")
```

### 2) IDE/编程助手（代码索引 = 资源；重构/测试 = 工具）

```python
# server: 暴露仓库检索与重构命令
@resource(path="/code/symbols?repo={repo}&q={q}")
def search_symbol(repo: str, q: str): ...
@tool(name="code.refactor", desc="对指定文件范围进行重构")
def refactor(file: str, start: int, end: int, patch: str): ...

# client: 先查符号，再让LLM生成补丁并调用重构
symbols = cli.get_resource("/code/symbols?repo=web&q=AuthService")
patch = llm.diff_proposal(symbols)
cli.call_tool("code.refactor", {"file":"auth.ts","start":10,"end":120,"patch":patch})
```

### 3) 运营/报表自动化（把“写Excel/画图/发飞书”都当工具）

```python
# server 侧
@tool("sheet.append_rows")  # 追加数据
def append_rows(sheet_id: str, rows: list): ...
@tool("chart.export_png")
def chart_png(data: list, x: str, y: str): ...
@tool("im.send")
def send_im(channel: str, text: str, image_path: str=None): ...

# client 侧
rows = [{"dt":"2025-11-04","uv":1234,"pv":4567}]
cli.call_tool("sheet.append_rows", {"sheet_id":"marketing", "rows":rows})
png = cli.call_tool("chart.export_png", {"data":rows, "x":"dt", "y":"pv"})
cli.call_tool("im.send", {"channel":"ops", "text":"今日PV更新", "image_path":png["path"]})
```

### 4) 质检/制造场景（设备数据=资源；处置动作=工具）

```python
# 设备数据流（资源）
@resource("/iot/metric?line=A01&window=5m")
def latest_metrics(line: str, window: str): ...

# 处置动作（工具）
@tool("device.set_speed")
def set_speed(line: str, rpm: int): ...
@tool("ticket.create")
def create_ticket(line: str, reason: str): ...

# client：基于阈值+模型判断后自动处置
m = cli.get_resource("/iot/metric?line=A01&window=5m")
if anomaly_detect(m):
    cli.call_tool("device.set_speed", {"line":"A01","rpm":900})
    cli.call_tool("ticket.create", {"line":"A01", "reason":"振动异常，已降速"})
```



# 第二部分：MCP核心架构与四大核心概念

* * *

## a. MCP 架构全景图详解

MCP 的整体结构分为四层，可以直观理解为一条“模型→协议→工具/数据”的信息通道。

```
┌──────────────────────────────────────────────┐
│                 LLM / 应用层                 │
│     （ChatGPT / Claude / DeepSeek / Dify）     │
└──────────────────────────────────────────────┘
                     │ ↑
        Prompt / 调用 |   响应 / 输出
                     ↓ │
┌──────────────────────────────────────────────┐
│         MCP Client（模型上下文层）           │
│   - 负责与 Server 建立通信连接                │
│   - 向 LLM 暴露 “Resources / Tools” 接口      │
└──────────────────────────────────────────────┘
                     │
       JSON-RPC / WebSocket / HTTP 通信协议
                     │
┌──────────────────────────────────────────────┐
│         MCP Server（能力暴露层）              │
│   - 把外部系统的功能标准化封装               │
│   - 暴露为四类能力：                         │
│       ① Resources（资源）                    │
│       ② Tools（工具）                        │
│       ③ Embeddings（嵌入）                   │
│       ④ Transports（传输层）                 │
└──────────────────────────────────────────────┘
                     │
             数据库 / API / 文件系统 / 知识库
```

* * *

## b. 四大核心概念详解

### i. Resources（资源）

**定义：**  
Resource 是 MCP Server 向模型暴露的“数据对象接口”，可以理解为**知识或数据的容器**。  
模型通过资源接口可以**直接访问结构化或半结构化信息**，不需要了解底层数据库或 API。

**代码演示：**

```python
from mcp import Server, resource

server = Server(name="crm-data")

@resource(path="/customers")
def list_customers():
    # 模拟数据库查询
    return [
        {"id": 1, "name": "张三", "credit": 720},
        {"id": 2, "name": "李四", "credit": 660},
    ]

@resource(path="/customers/{id}")
def get_customer(id: int):
    return {"id": id, "name": "张三", "credit": 720}
```

**讲解方式：**

* 可以把它比作数据库中的**表视图（View）**，模型直接通过 `get_resource("/customers/1")` 拿到内容。

* 适合暴露：客户档案、财报数据、产品清单、文档知识库、IoT传感数据等。

**课堂演示：**

```
client.get_resource("/customers/1")
→ {"id":1, "name":"张三", "credit":720}
```

* * *

### ii. Tools（工具）

**定义：**  
Tool 是 MCP Server 对外暴露的“可执行动作”，模型可以通过调用 Tool 来完成任务，类似 Function Calling 中的函数。  
但 MCP 的工具是**动态可发现**的，不用硬编码。

**代码演示：**

```python
from mcp import tool

@tool(name="update_credit", desc="修改客户信用分")
def update_credit(customer_id: int, delta: int):
    # 模拟执行逻辑
    new_score = 700 + delta
    return {"ok": True, "new_credit": new_score}
```

**讲解方式：**

* Tool = “可执行能力”，LLM 通过调用它来实现业务动作。

* 可以理解为“API 层的统一抽象”。

* 比如生成报告、发邮件、更新数据库、触发告警、调设备等。

**课堂演示：**

```
client.call_tool("update_credit", {"customer_id":1, "delta":10})
→ {"ok": True, "new_credit":710}
```

* * *

### iii. Embeddings（嵌入）

**定义：**  
Embedding 是 MCP 在资源层之上的“向量表示模块”，用于在 MCP 内部完成语义检索、相似度匹配等任务。  
Server 可以暴露“向量索引接口”，Client 或模型可以直接访问嵌入结果。

**代码演示：**

```python
from mcp import Server, embedding

server = Server(name="kb-embedding")

@embedding(index="policy-faq")
def embed_text(text: str):
    # 模拟嵌入生成
    import numpy as np
    np.random.seed(hash(text) % 100)
    return np.random.rand(768).tolist()  # 768维向量
```

**讲解方式：**

* 类似 LangChain 的 `VectorStore`。

* MCP 把 “Embedding” 作为一等公民，让模型能**直接访问企业知识库的语义空间**。

* 适合实现 **RAG**（检索增强生成）或 **多模态匹配**。

**课堂演示：**

```
client.get_embedding("policy-faq", "请假政策")
→ [0.126, 0.454, 0.672, ...]  # 向量结果
```

* * *

### iv. Transports（传输层）

**定义：**  
Transport 是 MCP 的底层通信协议层，负责 Client 与 Server 的数据传输与状态同步。  
当前 MCP 支持以下传输机制：

* **HTTP(S)**：适合云端部署。

* **WebSocket**：支持实时双向通信。

* **Stdio / Unix Socket**：用于本地 Agent、IDE 集成。

**讲解方式：**  
可以把 Transport 看作是 MCP 的“电缆”，保证指令、资源、工具的请求在模型与服务端之间顺畅传输。

**图示：**

```
        ┌───────────────┐
        │   LLM 应用层  │
        └───────┬───────┘
                │
      ┌─────────▼──────────┐
      │ MCP Client (JSON-RPC)│
      └─────────┬──────────┘
                │  Transport
                │
      ┌─────────▼──────────┐
      │ MCP Server (工具层) │
      └────────────────────┘
```

**代码演示（模拟WebSocket连接）：**

```python
# 伪示例
client = Client("ws://localhost:8080/mcp")
client.connect()
client.call_tool("send_email", {"to": "user@corp.com"})
```

* * *

## 小结：四大核心模块之间的关系

| 模块             | 作用          | 类比         |
| -------------- | ----------- | ---------- |
| **Resources**  | 提供静态/动态数据   | 数据库表、文件、文档 |
| **Tools**      | 执行动作或任务     | API、函数     |
| **Embeddings** | 语义检索与智能检索接口 | 向量库        |
| **Transports** | 传输与通信通道     | 网络电缆、协议层   |

**一句话总结架构：**

> MCP = 用标准协议（Transports）连接模型和外部世界，  
> 通过资源（Resources）传数据，工具（Tools）做事，嵌入（Embeddings）提供智能检索。


