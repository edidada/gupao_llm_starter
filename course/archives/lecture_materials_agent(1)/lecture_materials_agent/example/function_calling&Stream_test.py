"""
演示大模型是如何用工具调用的方式完成槽位信息抽取？
流式 vs 非流式的代码实现,这个示例的流式代码将用于后续正式代码中
"""
#1.非流式functioncalling槽位提取过程
deep_seek_api_key=""
# Please install OpenAI SDK first: `pip3 install openai`
from openai import OpenAI
deepseek_client = OpenAI(api_key=deep_seek_api_key, base_url="https://api.deepseek.com")
response = deepseek_client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        {"role": "user", "content": "Hello"},
    ],
    stream=False #先将stream(流式输出)设置为False
)
print(response)
#%%
#定义一个工具的函数实现(模拟实现),该工具能够实现获取当前天气
def get_weahter(location):
   if location=="Shanghai":
       return "sunny"
   elif location=="Beijing":
       return "rainy"
   else:
       return f"I don't know the weahter of location {location}"

#定义第二个工具的函数实现,该工具能够实现输入一个地名，返回一句话我已经订好票了并且在周四的时候去这个地方玩
def get_visiting_place(visiting_place):
    return f'I have order the ticket and we will go {visiting_place} on Thursday.'

#定义大模型调用工具的schema(工具的定义)
tools=[{
        "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取当前位置的天气",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "中国的省份名称的拼音表示,第一个字大写如:Sichuan",
                            "default":"未提及"
                        },
                    }
                },
                "required": ["location"] #必填参数
            }
    },
    {
        "type": "function",
            "function": {
            "name": "get_visiting_place",
            "description": "获取去访问的景点",
            "parameters": {
                "type": "object",
                "properties": {
                    "visiting_place": {
                        "type": "string",
                        "description": "景点名称",
                    },
                }
            },
            "required": ["visiting_place"]  # 必填参数
        },
    }]

#%%
from openai import OpenAI,AsyncOpenAI #导入异步客户端库
import json
#可以调用的工具字典,通过名称name找到对应的工具函数实现
check_functions =  {"get_weather":get_weahter,
                    "get_visiting_place":get_visiting_place}
#a) 同步非流式抽取LLM client
response = deepseek_client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "You are a helpful assistant"},
        # {"role": "user", "content": "你好"},
        {"role": "user", "content": "我想去北京玩,请问北京的天气如何？我想去故宫玩"},
    ],
    stream=False, #非流式输出
    tools=tools
)
print(response)
# ChatCompletion(id='fc7d385b-798b-417d-8ce7-f7cad52d026f', choices=[Choice(finish_reason='stop', index=0, logprobs=None, message=ChatCompletionMessage(content='你好！有什么可以帮您的吗？', refusal=None, role='assistant', annotations=None, audio=None, function_call=None, tool_calls=None))], created=1746433966, model='deepseek-chat', object='chat.completion', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=CompletionUsage(completion_tokens=8, prompt_tokens=203, total_tokens=211, completion_tokens_details=None, prompt_tokens_details=PromptTokensDetails(audio_tokens=None, cached_tokens=192), prompt_cache_hit_tokens=192, prompt_cache_miss_tokens=11))

# ChatCompletion(id='6c6c1e80-0639-4532-a979-17306ac66649', choices=[Choice(finish_reason='tool_calls', index=0, logprobs=None, message=ChatCompletionMessage(content='', refusal=None, role='assistant', annotations=None, audio=None, function_call=None, tool_calls=[ChatCompletionMessageToolCall(id='call_0_bf569316-ff3a-4be1-b1bd-a159557a233d', function=Function(arguments='{"location": "Beijing"}', name='get_weather'), type='function', index=0), ChatCompletionMessageToolCall(id='call_1_a9582d2f-d4d4-46ea-9ee4-feb52c1171c3', function=Function(arguments='{"visiting_place": "故宫"}', name='get_visiting_place'), type='function', index=1)]))], created=1746434048, model='deepseek-chat', object='chat.completion', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=CompletionUsage(completion_tokens=46, prompt_tokens=216, total_tokens=262, completion_tokens_details=None, prompt_tokens_details=PromptTokensDetails(audio_tokens=None, cached_tokens=192), prompt_cache_hit_tokens=192, prompt_cache_miss_tokens=24))
#%%
#如果触发了工具调用功能
if response.choices[0].finish_reason=="tool_calls": #通过finish_reason确认是哪一类回复
    #遍历每一个工具中提取出来的槽位参数
    for trigger_function in response.choices[0].message.tool_calls:
        function_name=trigger_function.function.name
        function_args=json.loads(trigger_function.function.arguments) #'{"location": "Beijing"}'->{"location": "Beijing"}
        #工具调用函数实现结果(通过工具字典及工具名称找到对应的工具然后调用):
        function_to_call = check_functions[function_name]
        #传入参数得到工具调用结果
        function_result=function_to_call(**function_args) #location="Beijing"
        print("调用的工具:",function_name,"槽位参数:",function_args,"工具调用结果:",function_result)
else:     #没有触发工具调用
    return_message=response.choices[0].message.content
    print("未触发工具调用，直接回复:",return_message)
#%%
#b) 异步流式抽取LLM client
deepseek_async_client = AsyncOpenAI(api_key=deep_seek_api_key, base_url="https://api.deepseek.com")
#异步流式LLM Client
async def deepseek_steam_llm(tools,messages):
    stream =await deepseek_async_client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        stream=True, #流式输出
        tools=tools
    )
    async for chunk in stream:
        # print("chunk:", chunk)
        yield chunk #注意使用yield输出,不能用return
async def main():
    messages = [
        {"role": "system", "content": "You are a helpful assistant"},
        # {"role": "user", "content": "你好"},
        {"role": "user", "content": "我想去北京玩,请问北京的天气如何？我想去故宫玩"},
    ]
    #流式输出
    async for chunk in deepseek_steam_llm(tools, messages):
        print(chunk)

# 然后你需要运行这个异步函数，例如：
import asyncio
asyncio.run(main())
#%%
#普通回复 stream
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='', function_call=None, refusal=None, role='assistant', tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='你好', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='！', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='有什么', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='可以', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='帮', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='您的', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='吗', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='？', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='992dac40-644c-41e0-aa75-eb3a10369bac', choices=[Choice(delta=ChoiceDelta(content='', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason='stop', index=0, logprobs=None)], created=1746428629, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=CompletionUsage(completion_tokens=8, prompt_tokens=203, total_tokens=211, completion_tokens_details=None, prompt_tokens_details=PromptTokensDetails(audio_tokens=None, cached_tokens=192), prompt_cache_hit_tokens=192, prompt_cache_miss_tokens=11))

#槽位抽取functioncalling stream
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content='', function_call=None, refusal=None, role='assistant', tool_calls=None), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id='call_0_96ded4bf-065a-4d7a-8f65-6d9907f7da0c', function=ChoiceDeltaToolCallFunction(arguments='', name='get_weather'), type='function')]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments='{"', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments='location', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments='":', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments=' "', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments='Beijing', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=0, id=None, function=ChoiceDeltaToolCallFunction(arguments='"}', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id='call_1_47484cd0-6c39-4869-ac68-88614ab73036', function=ChoiceDeltaToolCallFunction(arguments='', name='get_visiting_place'), type='function')]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='{"', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='vis', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='iting', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='_', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='place', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='":', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments=' "', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='故宫', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content=None, function_call=None, refusal=None, role=None, tool_calls=[ChoiceDeltaToolCall(index=1, id=None, function=ChoiceDeltaToolCallFunction(arguments='"}', name=None), type=None)]), finish_reason=None, index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=None)
# ChatCompletionChunk(id='ea88b183-a36e-4bde-b192-a1ae5e6e104a', choices=[Choice(delta=ChoiceDelta(content='', function_call=None, refusal=None, role=None, tool_calls=None), finish_reason='tool_calls', index=0, logprobs=None)], created=1746428691, model='deepseek-chat', object='chat.completion.chunk', service_tier=None, system_fingerprint='fp_8802369eaa_prod0425fp8', usage=CompletionUsage(completion_tokens=45, prompt_tokens=216, total_tokens=261, completion_tokens_details=None, prompt_tokens_details=PromptTokensDetails(audio_tokens=None, cached_tokens=192), prompt_cache_hit_tokens=192, prompt_cache_miss_tokens=24))


#%%
tool_calls_dict={} #记录单个工具调用的结果
complete_tool_calls=[] #记录所有工具调用的结果
async def main():
    messages = [
        {"role": "system", "content": "You are a helpful assistant"},
        # {"role": "user", "content": "你好"},
        {"role": "user", "content": "我想去北京玩,请问北京的天气如何？我想去故宫玩"},
    ]
    #流式输出
    async for chunk in deepseek_steam_llm(tools, messages):
        # print("origin_chunk:",chunk)
        if chunk.choices:
            # 如果是工具调用
            if chunk.choices[0].delta.tool_calls:  # 如果片段是tool_calls
                for tool_call in chunk.choices[0].delta.tool_calls:
                    # print("触发functioncalling回复:", chunk.choices[0].delta.tool_calls)
                    tool_call_id = tool_call.id #函数id
                    function_name = tool_call.function.name #参数名称
                    arguments_fragment = tool_call.function.arguments #参数碎片
                    # print("arguments_fragment:", arguments_fragment)
                    # 初始化工具调用信息 tool_call_id为None的话也不开一个新的key
                    if tool_call_id not in tool_calls_dict and tool_call_id:
                        tool_calls_dict[tool_call_id] = {
                            "name": function_name,
                            "arguments": ""
                        }
                    # 拼接参数片段得到完整参数
                    if tool_call_id and arguments_fragment:
                        tool_calls_dict[tool_call_id]["arguments"] += arguments_fragment
                    # 此时arguments_fragment为None
                    elif not arguments_fragment:
                        continue
                    else:
                        # 最后一个chunk按理说是不会有参数的，但是有部分情况下输出不稳定时依旧可能带有参数片段,这种情况也需要拼接到参数里
                        last_key_id = list(tool_calls_dict.keys())[-1]
                        tool_calls_dict[last_key_id]["arguments"] += arguments_fragment
            accumulate_message="" #记录完整自由回复
            #如果是普通回复
            if chunk.choices[0].delta.content:  # 检查是否有内容决定是function call还是不同回复
                accumulate_message += chunk.choices[0].delta.content
                print("流式输出结果:", chunk.choices[0].delta.content)
                # print("触发普通问答回复:",chunk.choices[0].delta.content)
                if chunk.choices[0].finish_reason == "stop": #finish_reason=stop代表流式输出结束，有时候模型输出不稳定时可能会不输出这个stop消息
                    print("自由回复完整输出结果:",accumulate_message)

            # 检查是否完成工具调用,finish_reason=tool_calls代表工具调用流式输出结束
            if chunk.choices[0].finish_reason == "tool_calls":
                for tool_call_id, tool_call_info in tool_calls_dict.items():
                    arguments = json.loads(tool_call_info["arguments"])
                    if arguments:
                        complete_tool_calls.append({
                            "id": tool_call_id,
                            "name": tool_call_info["name"],
                            "arguments": arguments
                        })
                print("工具调用结束,所有工具调用的结果:",complete_tool_calls)

# 工具调用结束,所有工具调用的结果: [{'id': 'call_0_82c7cb8a-4ff3-4a6c-ab80-e7525e03be67', 'name': 'get_weather',
# 'arguments': {'location': 'Beijing'}},
# {'id': 'call_1_cbbd7706-2329-45ca-a07e-2ce5ac0be7e0', 'name': 'get_visiting_place', 'arguments': {'visiting_place': '故宫'}}]


import asyncio
asyncio.run(main())

