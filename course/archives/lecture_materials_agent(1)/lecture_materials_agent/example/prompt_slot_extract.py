"""
使用提示词进行槽位抽取示例
"""
#%%
# Please install OpenAI SDK first: `pip3 install openai`
deep_seek_api_key=""
from openai import OpenAI
def get_slot_info(message):
    deepseek_client = OpenAI(api_key=deep_seek_api_key, base_url="https://api.deepseek.com")
    prompt = f"""你是一个槽位抽取大师,你善于从用户会话中抽取时间、地点，请注意时间需要按照标准时间格式表示,例如:06:00 AM,地点需要按照首字大写拼音表示
    请按照json格式返回结果,如：{{"time":"07:03 AM","location":"Beijing"}}
    举例:
    输入:我下午三点和我朋友去北京玩
    输出:{{"time":"15:03 PM","location":"Beijing"}}
    输入:我晚上7:15要飞上海
    输出:{{"time":"19:15 PM","location":"Shanghai"}}

    输入:{message}
    输出:"""
    response = deepseek_client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    print(response.choices[0].message.content)
    return response
get_slot_info(message="你好") #我早上六点50分洗脸刷牙去青岛
# {"time":"06:50 AM","location":"Qingdao"}
# try
#
# except: