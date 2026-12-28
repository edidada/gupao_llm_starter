from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.utilities import SQLDatabase
from langchain_community.vectorstores import FAISS
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_openai import ChatOpenAI
from sqlalchemy import create_engine, inspect

# 目前使用qwen的大语言模型作为
llm = ChatOpenAI(base_url='https://dashscope.aliyuncs.com/compatible-mode/v1',
                 api_key="sk-565a6***************1806ec8",
                 model="qwen2.5-72b-instruct", temperature=0.7)

# 使用dashscope的embedding模型
embeddings = DashScopeEmbeddings(
    model="text-embedding-v2",
    dashscope_api_key="sk-565a6***************1806ec8")

db_user = 'iliebe_cms'
db_password = 'REDACTED'
db_name = 'iliebe_cms'
db_host = '101.43.151.202:3306'
connection_string  = f'mysql+pymysql://{db_user}:{db_password}@{db_host}/{db_name}'
def link_db():
    """
     链接数据库 返回数据库的链接信息
    :return: db
    """
    db = SQLDatabase.from_uri(connection_string)
    return db


def get_schema(_):
    """
    获取数据库表结构
    :return: 返回所有数据库表结构
    """
    db = link_db()
    table = db.get_usable_table_names()
    table_info = get_schema_info(table)
    return table_info

def get_schema_info(table_name):
    """
    获取数据库表结构
    :return: 返回所有数据库表结构
    """
    schema_info = []
    engine = create_engine(connection_string)
    inspector = inspect(engine)
    for table in table_name:
        columns = inspector.get_columns(table)
        # 提取字段名
        field_names = [f"{column['name']}:{column['type']}" for column in columns]
        schema_info.append(f'{table}:{field_names}')
    return schema_info
def chunk2vector(chunk, embeddings):
    vector = FAISS.from_texts(
        texts=chunk,
        embedding=embeddings  # 设置 embedding model
        )
    return vector

def llm_chain(vetcor):
    template = """
            You are a professional database query assistant who needs to answer users' questions based on the database table structure, and you need to return an SQL query statement instead of answering the question. And there is no need to return mrakdown code format
            Write an SQL query based on the following table architecture to answer user questions:
            {schema}
            Question: {question}
            SQL query:"""
    prompt = ChatPromptTemplate.from_template(template)
    retriever = vetcor.as_retriever()
    sql_response = (
            RunnableParallel({"schema": retriever, "question": RunnablePassthrough()})
            | prompt
            | llm.bind(stop=["\nSQLResult:"])
            | StrOutputParser()
    )
    return sql_response

def llm_answer(question):
    schema = get_schema('')
    vector = chunk2vector(schema, embeddings)
    chain = llm_chain(vector)
    answer = chain.invoke(question)
    return answer