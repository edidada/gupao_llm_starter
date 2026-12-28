"""
本文件用于编写会话处理主程序
"""
#%%
import sys
import os
import asyncio
import time
import httpx
import requests
import json
import random
import copy
from NewDB import *
from datetime import datetime
import openai
from openai import AsyncOpenAI,OpenAI
#导入工具类
from tools_definition import tool_config
tool_config=tool_config()
tool_list=tool_config.tools_list
print(tool_list)
#%%
#导入配置类
from Consult_config import consult_config
#%%
# class consult_config():
#     api_key="123"
#     slot_table_name="slot_info_dict_table"

config=consult_config()


# 导入函数
from function_utils import stream_string,get_next_message_by_slots,\
    FunctionCallSummaryConfig,sort_nested_dict,deepseek_chat_completion,deepseek_chat_completion_norm_chat

# 后续需要调用的functioncalling工具函数,可以通过"key"找到对应的函数
check_functions =  {"get_academic_info":FunctionCallSummaryConfig.get_academic_info,
                    "get_major_info":FunctionCallSummaryConfig.get_major_info,
                    "get_object_info":FunctionCallSummaryConfig.get_object_info,
                    "get_scholarship_info":FunctionCallSummaryConfig.get_scholarship_info,
                    "get_budget_info":FunctionCallSummaryConfig.get_budget_info,
                    "get_other_info":FunctionCallSummaryConfig.get_other_info}
# print(check_functions)
#系统提示词
system_prompt = "你是一个从聪明的人工智能助手，你能将用户的输入进行拆解，并调用插件获取信息"
#%%
tool_list=tool_config.tools_list

#groupid_slots_dict={"groupId":"132","slots_info_dict":{...},created_time:"xxx",type:"留学咨询"}
#groupid_slots_dict.get(groupId)
groupid_slots_dict={}
async def chat_round(current_message,history,groupId="12"): #question, history   current_message,history
    print("current_message:",current_message)
    #读取当前用户的槽位填充情况
    current_time=str(datetime.now())
    db_client=await connect()  # 连接数据库
    #读取数据库中历史轮次存放的槽位抽取字典
    past_filled_slots= await Read_SlotInfo(db_client,table_name=config.slot_table_name, group_id=groupId)
    if past_filled_slots:
        past_filled_slots=past_filled_slots[0]
        all_filled_slots=copy.deepcopy(json.loads(past_filled_slots['slots_info_dict']))  # 获取 slots_info_dict 字段的值
        # 对读取到的字典排序
        all_filled_slots=sort_nested_dict(input_dict=all_filled_slots)
        print("历史该用户槽位填充结果：", past_filled_slots)
    #如果是新用户(库中无槽位记录用户)则新建需要抽取的槽位列表
    else:
        all_filled_slots = copy.deepcopy(tool_config.slot_dict)
        print("json.dumps(tool_config.slot_dict):",tool_config.slot_dict)
        insert_params=(groupId, json.dumps(tool_config.slot_dict),current_time,"中介留学")
        # db_client = await ensure_connection(db_client)
        await insert_SlotInfo(db_client, table_name=config.slot_table_name, data_to_insert=insert_params)
    #排个序
    all_filled_slots = sort_nested_dict(input_dict=all_filled_slots)
    print(f"本轮初始情况下的用户槽位:,{all_filled_slots}")

    #对于首轮消息,发送固定引导语
    if len(history)==0:
        await close_db(db_client)
        #您是否有心仪的留学院校？您计划申请本科、硕士、博士学位呢？
        introduce_message="欢迎来到老刘留学中介，我是您的个人助理小刘，能快速为您办理中介留学，请问您是否有心仪的留学院校？您计划申请本科、硕士、博士学位呢？"
        print("introduce_message:",introduce_message)
        async for chunk in stream_string(introduce_message, chunk_size=3):
            yield chunk
        # history.append({"role": "assistant", "content": introduce_message})
        return
    # 重组history,增加上system_prompt
    new_history_list=[]
    #拼接系统提示词
    new_history_list.append({"role": "system", "content": system_prompt})
    new_history_list.extend(history) #追加上历史记录
    new_history_list.append({"role":"user","content":current_message})
    # 存放本轮对话触发的所有工具调用的函数中缺失的参数
    total_missing_field=[]
    accumulate_message=""
    tool_calls_dict = {} #存放单一工具调用的信息
    complete_tool_calls=[] #存放所有工具调用的信息
    is_first_call=False
    # print("传入智能体的当前tool_list:",main_tool_list)
    await close_db(db_client)  # 关闭数据库连接
    #槽位信息本轮是否更新，文件只能生成一次由前端控制
    print("当前进入模型的tool_list:",tool_list,"new_history_list:",new_history_list)

    async for chunk in deepseek_chat_completion(tool_list, new_history_list):
        # print("origin_chunk:",chunk)
        if chunk.choices: #元数据不要
            # 如果是工具调用
            if chunk.choices[0].delta.tool_calls:
                for tool_call in chunk.choices[0].delta.tool_calls:
                    # print("触发functioncalling回复:", chunk.choices[0].delta.tool_calls)
                    tool_call_id = tool_call.id
                    function_name = tool_call.function.name
                    arguments_fragment = tool_call.function.arguments
                    # print("arguments_fragment:", arguments_fragment)
                    # 初始化工具调用信息 tool_call_id为None的话也不开一个新的key
                    if tool_call_id not in tool_calls_dict and tool_call_id:
                        tool_calls_dict[tool_call_id] = {
                            "name": function_name,
                            "arguments": ""
                        }
                    # 拼接参数片段n
                    if tool_call_id and arguments_fragment:
                        tool_calls_dict[tool_call_id]["arguments"] += arguments_fragment
                    #此时arguments_fragment为None
                    elif not arguments_fragment:
                        continue
                    else:
                        # 获取最后一个有key的值,
                        last_key_id = list(tool_calls_dict.keys())[-1]
                        tool_calls_dict[last_key_id]["arguments"] += arguments_fragment
                # print("当前tool_calls_dict检查点:", tool_calls_dict)
            if chunk.choices[0].delta.content:  # 检查是否有内容决定是function call还是不同回复
                accumulate_message += chunk.choices[0].delta.content
                # print("触发普通问答回复:",chunk.choices[0].delta.content)
                if chunk.choices[0].finish_reason == "stop":
                    yield chunk.choices[0].delta.content
                    #将回复保存为历史记录
                    # return
                # print(chunk.choices[0].delta.content, end="", flush=True)  # 流式输出
                # history.append({"role": "assistant", "content": accumulate_message})
                yield chunk.choices[0].delta.content # + "\n"

           # 检查是否完成工具调用,此时chunk.choices[0].delta.tool_calls=None
            if chunk.choices[0].finish_reason == "tool_calls":
                print("工具调用结束")
                for tool_call_id, tool_call_info in tool_calls_dict.items():
                    # if '}' not in tool_call_info["arguments"]:
                    #     tool_call_info["arguments"] += '}'
                    arguments = json.loads(tool_call_info["arguments"])
                    if arguments:
                        complete_tool_calls.append({
                            "id": tool_call_id,
                            "name": tool_call_info["name"],
                            "arguments": arguments
                        })
    #结构： [{'id': 'call_0_82c7cb8a-4ff3-4a6c-ab80-e7525e03be67', 'name': 'get_weather', 'arguments': {'location': 'Beijing'}},
# {'id': 'call_1_cbbd7706-2329-45ca-a07e-2ce5ac0be7e0', 'name': 'get_visiting_place', 'arguments': {'visiting_place': '故宫'}}]

    print(f"本轮调用的所有工具列表:{complete_tool_calls}")
    function_name_list=[]
    #槽位是否发生改变标识符
    is_slot_changed_for_half_generation=False
    #如果发生了工具调用
    if complete_tool_calls:
        whole_function_response=""
        #槽位缺失时反问的话术
        format_message1 = random.choice(["十分感谢提供：\n","好的，我已记录：\n","感谢提供：\n","收到反馈：\n"])
        current_round_slots_info = format_message1
        # 将所有函数调用的结果拼接到消息列表里
        # 解析所有需要调用的函数及参数
        for tool_call in complete_tool_calls:
            one_tool_missing_fields = []
            function_name = tool_call.get("name","")
            function_name_list.append(function_name)
            # print("当前正在处理function:",function_name)
            function_to_call = check_functions[function_name]
            # print("tool_call.get(arguments,""):",tool_call.get("arguments",""))
            function_args =tool_call.get("arguments","")

            one_tool_missing_fields.extend([k.strip() for k in tool_config.slot_dict.get(function_name, [])])  # 当前function的全量槽位
            for key, value in function_args.items():
                if value!= "" and value not in  ["未提到","未提供"]:  # value如果是未提到、未提及说明也是没有填充内容需要反问 and '未提及' not in value and '未提到' not in value and '未提供' not in value
                    # print("missing_fields:", one_tool_missing_fields, "key:", key)
                    # 将当前提取到的槽位进行value的替换,并根据是否发生替换决定当前槽位信息是否进行本轮会话的总结(替换和新增说明需要再本轮总结)
                    # print("正在处理function:",function_name,"key:", key,"all_filled_slots:",all_filled_slots)
                    original_value=all_filled_slots[function_name].get(key,"")
                    # print("当前用户原始槽位信息:",original_value,"当前用户更新后的槽位信息:",value)
                    # 如果本轮value是空着、先空着需要检查工具的key对应的插件对应的话术是否出现在上两轮会话中,
                    # 如果没有出现则代表误提取需要remove，监测是否support的槽位值,并且当前槽位值尚未搜集到(已经搜集到的槽位值不参与check,否则会因为查不到上一轮会话记录出现unsupport情况)
                    # 如果历史槽位value非空,本轮遗忘了槽位则不进行更新历史的槽位信息
                    if  (original_value!="" and value=="") or (original_value!=""
                                                               and ('空着' in value or '不清楚' in value
                                                                                       or '暂未获取' in value or '留空' in value or '先空着' in value)):
                        one_tool_missing_fields.remove(key)
                        function_args[key]=original_value
                        continue
                    # 如果历史槽位信息发生改变则需要更新槽位,先检查旧的槽位和新的槽位之间的相似度,如果相似度高则替换,如果相似度低则追加
                    elif original_value!=value:
                        is_slot_changed_for_half_generation=True #槽位信息发生改变标识符号
                        all_filled_slots[function_name].update({key: value}) #历史槽位信息的调整与补充
                        # 本轮搜集到的槽位复述总结信息
                        temp_str = str(tool_config.params_schema.get(key))
                        #本轮出现的槽位信息更新内容:eg：目标院校:麻省理工
                        current_round_slots_info += f"{temp_str}:{value}\n"
                    if key in one_tool_missing_fields : #缺失的槽位列表中去除本轮提取到的信息
                        one_tool_missing_fields.remove(key)  # 去掉本轮触发的工具中已经填槽的答案

            # print("本轮会话填槽后得到的结果:", all_filled_slots,"当前函数缺失的槽位:",one_tool_missing_fields)
            # print("本轮搜集到的信息反馈current_round_slots_info:",current_round_slots_info)
            if len(one_tool_missing_fields)!=len([k.strip() for k in tool_config.slot_dict.get(function_name, [])]) and len(one_tool_missing_fields)>0:
                print("当前函数缺失部分槽位，需要继续搜集参数")
                total_missing_field.extend(one_tool_missing_fields)
                function_response='no_slots_info'
            elif len(one_tool_missing_fields)==0:
                # print("当前函数没有缺失槽位，触发function得到function_response")
                function_response = function_to_call(**function_args)
                print("函数调用执行结果function response:", function_response)
                # 如果只有一个参数且参数为未提到,由于会被pop,因此这里也是0不能调用安徽念书
                if '未提到' in function_response:
                    function_response = function_response.replace("未提到", "")
            else:
                print("当前函数缺失全量槽位,说明模型未提到任何参数，需要继续反问列表")
                function_response="no_slots_info"

            #如果有未提到说明不能调用function call
            # if 'no_slots_info' in function_response:
            #     # print("不能调用function call,参数缺失,不追加到本轮总结中")
            #     pass
            # 能调用function_call的情况下:查询历史记录中是否存在完全相同的内容，如果存在则不再追加到本轮总结中
            if function_response not in "".join([str(k.get("content","")) for k in new_history_list
                                                 if k.get("role","")=="assistant"]):
                whole_function_response+=function_response
            else:
                print("历史调用过相同的function call的结果,没必要重复总结和进行工具调用")

        # 将更新完的槽位update到数据库
        # print(f"更新数据库槽位:{all_filled_slots}")
        db_client=await connect()  # 连接数据库
        await update_SlotInfo(db_client,table_name=config.slot_table_name, group_id=groupId,
                              slots_info_dict=json.dumps(all_filled_slots),created_time=current_time)
        await close_db(db_client)  # 关闭数据库连接

        #将缺失的所有槽位追加形成本轮模板化反问，顺着用户的话题向下走 (1) 绩点 \n (2) 专业
        if total_missing_field:
            ask_message = '\n'.join([f"{i + 1}. {tool_config.params_schema.get(key)}" for i, key in enumerate(total_missing_field)])
            # print("槽位缺失需要ask_message:", ask_message)
            format_message = random.choice(["\n收到，请进一步提供", '\n明白，麻烦您告知一下', '\n还得辛苦您补充一下','\n能否麻烦您再提供','\n方便的话，还希望您能提供'])
            #将本轮获取到的槽位信息进行内容追加反馈，同时询问触发的其它function的缺失信息
            missing_slot_ask_prompt =current_round_slots_info+f"{format_message}:\n{ask_message}\n"
            # print("反问用户的话术:", missing_prompt)
            # print(f"本轮回复客户的message:{missing_slot_ask_prompt}")
            async for chunk in stream_string(missing_slot_ask_prompt, chunk_size=3):
                yield chunk #+"\n"
            # history.append({"role": "assistant", "content": missing_slot_ask_prompt})
            return
            # print("触发的function缺失的槽位信息:", missing_prompt)
        else: #如果没有缺失的槽位则完成本次业务,进行总结
            next_collect_slot_list,is_all_field_missing_flag,theme=get_next_message_by_slots(all_filled_slots)
            if next_collect_slot_list: #如果有接下来需要搜集信息的槽位
                # if is_first_call:
                #     next_message=""   #introduction
                # else:
                    # 如果有调用function得到返回结果需要进行总结:
                if whole_function_response:
                    prefix_summary = random.choice(['已收到您的反馈：\n', "感谢告知：\n","感谢提供信息：\n"])
                else:
                    prefix_summary = ""
                #如果有部分槽位缺失走拼接话术
                if not is_all_field_missing_flag: #False
                    format_message = random.choice(["方便说下", '我们继续，', '另外，', '', '那么，', '我还想知道'])
                    inadequte_message="、".join([f"{tool_config.params_schema.get(key)}" for i,key in enumerate(next_collect_slot_list)])
                   # 如果试用期开始时间与试用期结束时间同时在文本串中则需要改成试用期起止时间
                    print("下一个需要问的主题为:", theme, "标准话术:", inadequte_message)
                else: #如果全部槽位缺失走预定义话术逻辑 #这里需要实例化随机询问下一步补充信息的话术
                    inadequte_message=tool_config.main_question_schema.get(theme,"")
                    print("下一个需要问的主题为:",theme,"标准话术:",inadequte_message)
                    format_message=""
                next_message=prefix_summary+whole_function_response+f"\n{format_message}".strip()+inadequte_message.strip()
                print("next_message:",next_message)
                # print(f"总结收到的信息,并拉起下一步需要搜集的信息:{next_message}")
                async for chunk in stream_string(next_message, chunk_size=3):
                    yield chunk #+ "\n"
                # history.append({"role": "assistant", "content": next_message})
                return
            # 如果没有解析的槽位说明信息都已经搜集完整了如果本轮槽位信息发生了改变
            elif not next_collect_slot_list and is_slot_changed_for_half_generation:
                all_filled_slots=sort_nested_dict(input_dict=all_filled_slots)
                new_all_filled_slots=all_filled_slots.copy()
                # print("信息已经搜集完成且槽位信息发生更新,则重新总结内容:",new_all_filled_slots)
                finished_yw_message=tool_config.final_message_template["conclusion_message"].format(
                    *[value for category in new_all_filled_slots.values() for value in category.values()]
                )
                print(f"发送告知用户信息搜集完成,等待人工客服人员后续联系的话术:{finished_yw_message}")
                async for chunk in stream_string(finished_yw_message, chunk_size=3):
                    yield chunk #+ "\n"
                # history.append({"role": "assistant", "content": finished_yw_message})
                #调用API
                return
            #如果没有槽位缺失并且历史槽位没有发生改变则调用没有工具的LLM自由对话.
            else:
                async for chunk in deepseek_chat_completion_norm_chat(messages=new_history_list[-2:]):
                    # print("槽位已经搜集完成且本轮会话槽位信息没有发生改变,仅对本轮会话进行问答",chunk.choices[0].delta.content)
                    accumulate_message+=chunk
                    yield chunk #+ "\n"
                # history.append({"role": "assistant", "content": accumulate_message})
                return




