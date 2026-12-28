"""
生产环境部署，API接口代码
pip install fastapi
SSE流式输出协议
"""
import time
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel
import hashlib
import time
from chat_process_client import *
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import StreamingResponse #StreamResponse
import os
import sys
import datetime
from collections import defaultdict
import json

app = FastAPI()
#解决跨域问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
#定义消息结构，data:{"groupId":"123","current_message":"你好","history":[{"role":"user","content":"你好"},
# {"role":"assistant","content":"请问有什么能帮到您的"}]}
class UserInput(BaseModel):
    groupId: str
    current_message: str
    history: list

# 构建符合SSE格式的异步生成器
async def build_sse_stream(request,user_input):
    try:
        current_message = user_input.get("current_message", "")
        groupId=user_input.get("groupId","")
        history=user_input.get("history", [])
        #调用服务处理函数流式返回结果
        async for chunk in chat_round(
            current_message,
            history,
            groupId,
        ):
            yield chunk
            print(f"本轮回复:{chunk}")
        return
    except Exception as e:
        print(f"大模型服务遇到问题:{e}")
        yield "ERROR"
        return

@app.post("/zjlx_chatbot")
async def sse_endpoint(request: Request):
    try:
        data = await request.json()
        print(f"收到的请求体:{data}")
        return StreamingResponse(build_sse_stream(request, data), media_type='text/event - stream') #StreamResponse
    except:
        print("出错了")
        async def general_error_stream():
            yield "大模型出错了"
        return StreamingResponse(general_error_stream(), media_type='text/event - stream')


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3313)
# nohup uvicorn server_api_prod:app --host 0.0.0.0 --port 3314 --workers 1 &
