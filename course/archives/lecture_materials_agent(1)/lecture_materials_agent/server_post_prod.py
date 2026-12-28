"""
生产环境接口模拟用户请求进行测试
"""
#%%
import requests
demo_url = "http://121.43.174.107:3314/zjlx_chatbot"
params = {
    "groupId": "123",
    "current_message": "你好",
    "history": []
}
params={"groupId":"123","current_message":"你好",
        "history":[{"role":"user","content":"你好"},{"role":"assistant","content":"您是否有心仪的留学院校？您计划申请本科、硕士、博士学位呢？"},
                   {"role":"user","content":"美国斯坦福大学博士"}]}
try:
    with requests.post(demo_url, json=params, stream=True, timeout=30) as response:
        if response.status_code == 200:
            # 设置编码（部分服务器可能未返回编码头）
            response.encoding = 'utf-8'  # :ml-citation{ref="8" data="citationList"}
            # 逐块处理数据
            for chunk in response.iter_content(chunk_size=1024, decode_unicode=True):
                if chunk:
                    # 处理流式数据（如实时展示或存储）
                    print(chunk, end='', flush=True)
        else:
            print(f"请求失败: HTTP {response.status_code}")

except requests.exceptions.Timeout:
    print("连接超时")
except requests.exceptions.ChunkedEncodingError:
    print("流式数据接收异常")
except Exception as e:
    print(f"未知错误: {str(e)}")
