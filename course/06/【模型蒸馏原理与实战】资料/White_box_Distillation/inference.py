from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
import torch
# 加载基础模型和tokenizer
student_model = AutoModelForCausalLM.from_pretrained(
    "/root/.cache/modelscope/hub/models/Qwen/Qwen3-1.7B",
    dtype=torch.float16,  # 根据你的硬件选择精度
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("/root/.cache/modelscope/hub/models/Qwen/Qwen3-1.7B")
# 加载LoRA权重
lora_path = '/root/autodl-tmp/White_Box_Distillation/results/checkpoint-60'
student_model = PeftModel.from_pretrained(student_model, lora_path)
student_model.eval()

# 推理函数
def inference(text, max_length=512):
    # 构建对话格式（根据Qwen2.5的格式）
    messages = [
        {"role": "user", "content": text}
    ]
    # 应用chat模板
    prompt = tokenizer.apply_chat_template(
        messages, 
        tokenize=False, 
        add_generation_prompt=True
    )
    
    # 编码输入
    inputs = tokenizer(prompt, return_tensors="pt").to(student_model.device)
    
    # 生成
    with torch.no_grad():
        outputs = student_model.generate(
            **inputs,
            max_length=max_length,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id
        )
    
    # 解码输出（跳过输入部分）
    response = outputs[0][inputs['input_ids'].shape[1]:]
    return tokenizer.decode(response, skip_special_tokens=True)

# 使用示例
while True:
    #text = "请解释一下机器学习的基本概念"
    #result = inference(text)
    print("问题:")
    question=input()
    answer=inference(question)
    print("回答:", answer)
