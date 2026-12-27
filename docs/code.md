# 从录屏整理的代码

[文件与时间索引](videos.md) · [网址](links.md) · [源文件清单](sources.md)

首批视频的代码依据画面重排，统一缩进并补齐导入、局部变量和被遮挡的连接部分。课堂密钥、个人路径均不收录。示例用于理解数据流，未连接真实服务。

## 配套源码阅读

在[源文件清单](sources.md)末尾查找 `RagHop/text2vec.py`。文件内的 `TextVector` 可与[第 13 课](videos.md#v13)对照阅读。

- 从 `get_vec` 追踪本地推理路径。看 `mean_pooling` 如何用注意力掩码排除填充位置，再按有效位置数求平均。
- 对比 `get_vec_api` 和 `get_vec_batch` 的分批处理，留意空输入分支返回的数据类型与形状。
- 在 `vector_similarity` 查看向量归一化和余弦相似度计算。这里只静态阅读了源码，未加载模型或调用服务。

## 02 · 天气查询

源文件 [02 0基础前置学习.mp4.mp4](videos.md#v02)。编辑器文件树可见 `Weather_Example.py`。16:58 展示模型调用，17:10 展示函数分派，17:58 展示参数定义，19:13 展示 HTTP 响应解析。录屏中的工具声明有可选的 unit，但分派处只取 location。下面保留这个分派方式，固定请求摄氏度，补上 HTTPS、超时和参数检查，改由调用者提供客户端与密钥。

```python
import json
import requests

functions = [{
    "name": "get_current_weather",
    "description": "查询城市当前天气",
    "parameters": {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "城市拼音，例如 Beijing"}
        },
        "required": ["location"]
    }
}]

def get_current_weather(location, api_key):
    response = requests.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"q": location, "appid": api_key, "units": "metric"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    weather = data["weather"][0]["description"]
    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    return f"{location} 当前天气：{weather}，温度：{temp}°C，湿度：{humidity}%"

def get_weather_response(user_query, client, api_key):
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": user_query}],
        functions=functions, function_call="auto",
    )
    call = response.choices[0].message.function_call
    if call and call.name == "get_current_weather":
        location = json.loads(call.arguments).get("location")
        if isinstance(location, str) and location.strip():
            return get_current_weather(location.strip(), api_key)
    return "请提供需要查询的城市。"
```

模型给出函数名和 JSON 参数，应用检查函数名后才发起网络请求。原片还有退出交互循环的分支，这里只保留单次处理。

## 05 · 提示词库与电商客服

源文件 [05 提示词工程(Prompt Engineering).mp4](videos.md#v05)。00:59:44 是 DeepSeek 提示词库中的客户端配置。画面没有展示全部初始化代码，下面用环境变量补齐密钥参数。

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.deepseek.com/",
    api_key=os.environ["DEEPSEEK_API_KEY"],
)
```

02:02:37 的《提示词工程讲义.md》是另一段独立示例。它使用 gpt-4o-mini，须单独提供能调用该模型的客户端。下面压缩了系统提示词，保留字段和缺失信息处理规则。

```python
system_prompt = """你是电商平台的智能客服。用 JSON 返回 answer 和 confidence。
answer 是简洁专业的回复，confidence 是 0 到 1 之间的小数。
缺少必要信息时，请礼貌地引导用户补充。"""

def chatbot(user_input, client):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
    )
    return response.choices[0].message.content
```

课堂输入是“帮我查一下订单”。应追问订单号。函数返回文本，调用者还需检查 JSON 是否可解析、字段是否齐全。

## 08 · Coze 格式化描述词

源文件 [08 掌握Coze玩转Al大模型应用.mp4](videos.md#v08)，01:29:44，工作流 `biaoqingbao_0919_1` 的“格式化描述词”节点。画面中有 Args 和 Promise 类型标注，下方改成普通 JavaScript，保留返回数组的方式。输入为多行文本，空白行跳过，每个非空行成为一条图像描述。

```javascript
async function main({ params }) {
  const infos = params.infos.split("\n").filter(info => info.trim() !== "");
  const ret = [];
  for (const info of infos) {
    ret.push(`${info}，突出主体，高光，强光，8K，高画质，高分辨率`);
  }
  return ret;
}
```

例如传入 `{params: {infos: "猫咪\n\n小狗"}}`，会得到两条描述词。接入后续批处理节点前，检查节点声明的输出是否为数组。

## 09 · 旅行工作流与数据库函数

源文件 [09 自动化AI工作流原理与实战.mp4](videos.md#v09)。01:20:52 的《Dify工作流编写要点.md》给出端到端设计示例。以下选取可辨认的旅行请求字段，日期键统一为下划线写法。

```json
{
  "start_date": "2025-10-02",
  "end_date": "2025-10-06",
  "budget_cny": 12000,
  "preferences": ["美食", "亲子", "避免红眼航班", "步行少"]
}
```

响应示例按日期组织，包含酒店候选、航班候选和景点闭馆信息。可用“有景点当天闭馆”作为调试用例，确认推荐结果已排除该景点。

01:27:20 的 Supabase 函数编辑器显示 PL/pgSQL 条件片段，返回类型为 jsonb。下方补全被截断的异常提示。画面没有给出完整函数，不能把前缀判断当作数据库权限控制。

```sql
IF upper(trim(clean_query)) NOT LIKE 'SELECT%' THEN
    RAISE EXCEPTION 'Only SELECT statements are allowed';
END IF;
```

## 13 · RAG 文档问答

源文件 [13 Embeddings和向量数据库.mp4](videos.md#v13)。画面标签可见 `rag.py` 与 `ragV2.py`。03:06 的配置使用 DashScope 的 `text-embedding-v2` 和兼容接口的 `qwen2.5-72b-instruct`，温度为 0.7。以下把这两个实例作为 embeddings 和 llm 注入，沿用录屏中的 LangChain 接口风格。依赖包括 langchain-community、langchain-core、langchain-text-splitters、pypdf 和 FAISS。

### 03:06、07:00 · 分块

TXT 按 UTF-8 加载。PDF 先合并页面并保存页码范围，再切分文本。画面注释写每 3 页，赋值却是 15，下方按赋值整理。500 和 50 是切片大小与重叠长度，按默认字符计数。

```python
from pathlib import Path
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

def text_chunk(file_path):
    docs = TextLoader(file_path, encoding="utf-8").load()
    return splitter.split_documents(docs)

def pdf_chunk(file_path):
    pages = PyPDFLoader(file_path).load()
    merged = []
    for i in range(0, len(pages), 15):
        group = pages[i:i + 15]
        merged.append(Document(
            page_content="\n".join(p.page_content for p in group).strip(),
            metadata={"start_page": i + 1, "end_page": i + len(group)},
        ))
    return splitter.split_documents(merged)
```

### 03:30、06:00 · 建索引与提问

画面中的英文提示词右端被截断，下方用中文改写。检索器和原始问题并行进入提示模板。每次调用都会重新建索引，复用同一份资料时可把建库移到问答循环外。

```python
def chunk2vector(docs, embeddings):
    return FAISS.from_documents(documents=docs, embedding=embeddings)

def llm_chain(vector, llm):
    prompt = ChatPromptTemplate.from_template(
        "根据资料回答，资料不足时说明无法判断。\n问题：{question}\n资料：{context}"
    )
    inputs = RunnableParallel({
        "context": vector.as_retriever(),
        "question": RunnablePassthrough(),
    })
    return inputs | prompt | llm | StrOutputParser()

def llm_an(file_path, question, embeddings, llm):
    load = {".pdf": pdf_chunk, ".txt": text_chunk}[Path(file_path).suffix.lower()]
    vector = chunk2vector(load(file_path), embeddings)
    return llm_chain(vector, llm).invoke(question or "hello")
```

### 03:45 · Streamlit 页面

界面示例使用《曲面打印机说明书》文本。以下将路径和两个实例作为参数传入，增加空输入保护。与上面两段放在同一个 Python 模块中使用。

```python
import streamlit as st

def interactive(file_path, embeddings, llm):
    st.title("RAG")
    with st.expander("RAG知识库"):
        question = st.text_input("您的问题是？")
        if question:
            st.write(llm_an(file_path, question, embeddings, llm))
```
