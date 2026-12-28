#%%
class consult_config():
    #调用的LLM API-KEY
    api_key="" #大模型的API_KEY
    base_url="" #大模型的反向代理地址
    db_host =""    # 改成自己的数据库地址eg:"122.43.174.198"
    dbname = ""  #改成自己的槽位表所在的数据库名称
    db_port=5432 #数据库端口号
    user =""  #数据库用户名
    password = "" #改成自己设置的数据库密码
    #槽位表
    slot_table_name=""

