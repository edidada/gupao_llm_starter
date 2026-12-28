from entry_agent import EntryAgent
import asyncio
import json


async def main():
    base_url = "http://localhost:9999"
    entry_agent = EntryAgent()
    
    print("正在发送代码生成请求...")
    print("请求内容: 帮我查一下今天上海的天气")
    print("=" * 50)
    
    # 存储完整的代码结果
    full_code = []
    
    async for chunk in entry_agent.invoke(
        base_url, prompt="帮我查一下今天上海的天气"
    ):
        # 解析响应
        chunk_dict = chunk.model_dump()
        
        # 检查是否有状态更新和消息内容
        result = chunk_dict.get('result', {})
        if result.get('kind') == 'status-update':
            status = result.get('status', {})
            message = status.get('message', {})
            if message and isinstance(message, dict):
                parts = message.get('parts', [])
                if parts:
                    text_part = parts[0].get('text', '')
                    full_code.append(text_part)
                    print(text_part, end='')
        
        # 检查是否完成
        if chunk_dict.get('result', {}).get('final') == True and \
           chunk_dict['result'].get('status', {}).get('state') == 'completed':
            print("\n\n" + "=" * 50)
            print("代码生成完成！")
            print("\n最终生成的代码:")
            print(''.join(full_code))


if __name__ == "__main__":
    asyncio.run(main())
