from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
import json
import pandas as pd

with open("data\\business_context.json", "r") as f:
    business_context = json.load(f)

with open("data\\golden_dataset.json", "r", encoding="utf-8") as f:
    golden_dataset = json.load(f)

with open("prompts.json", "r", encoding="utf-8") as f:
    prompts = json.load(f)

system_prompt = prompts['system']
user_prompt = prompts['user']

models = ['qwen2.5:0.5b', 'llama3.2:1b','gemma3:4b']
results = []

for model in models:
    llm = ChatOllama(model=model, temperature=0)
    for data in golden_dataset:
        output_dict = {}
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt.format(business_context=business_context, dm_content=data['input']))
        ]

        output = llm.invoke(messages)

        output_dict['model'] = model
        output_dict['id'] = data['id']
        output_dict['language'] = data['language']
        output_dict['input'] = data['input']
        output_dict['expected_behaviour'] = data['expected_behaviour']
        output_dict['output'] = output.content

        results.append(output_dict)

df = pd.DataFrame(results)
df.to_csv("model_outputs.csv", index=False, encoding="utf-8-sig")