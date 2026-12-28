from rag_liebe import llm_answer
from flask import Flask,request

app = Flask(__name__)

@app.route('/askQuestion', methods=['POST'])
def askQuestion():
    usr_question = request.form.get("usr_question")
    # 获取答案
    usr_ans = llm_answer(usr_question)
    return usr_ans

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5001)