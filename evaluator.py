import pandas as pd
import json
from OpenAI_model import llm
from pydantic import BaseModel, Field, computed_field
from langchain_core.messages import HumanMessage, SystemMessage

class evaluation(BaseModel):
    factual_correctness: int = Field(ge=0, lt=6)
    language_matching: int = Field(ge=0, lt=6)
    relevance: int = Field(ge=0, lt=6)
    naturalness: int = Field(ge=0, lt=6)
    conciseness: int = Field(ge=0, lt=6)

    @computed_field
    @property
    def weighted_score(self) -> float:
        return (
            self.factual_correctness * 30 +
            self.language_matching * 25 +
            self.relevance * 20 +
            self.naturalness * 15 +
            self.conciseness * 10
        ) / 5

    @computed_field
    @property
    def status(self) -> str:
        return "PASS" if self.weighted_score >= 70 else "FAIL"

model_outputs = pd.read_csv('model_outputs.csv')

with open("data\\business_context.json", "r") as f:
    business_context = json.load(f)

with open("prompts.json", "r", encoding="utf-8") as f:
    prompts = json.load(f)

system_prompt = prompts['system_evaluator']
user_prompt = prompts['user_evaluator']

structured_llm = llm.with_structured_output(evaluation)

eval_results = []
for _, row in model_outputs.iterrows():
    results = {}
    messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt.format(business_context=business_context, dm_content=row['input'], expected_behaviour=row['expected_behaviour'], expected_language=row['language'], generated_reply=row['output']))
            ]
    output = structured_llm.invoke(messages)

    results['factual_correctness'] = output.factual_correctness
    results['language_matching'] = output.language_matching
    results['relevance'] = output.relevance
    results['naturalness'] = output.naturalness
    results['conciseness'] = output.conciseness
    results['weighted_score'] = output.weighted_score
    results['status'] = output.status

    eval_results.append(results)

eval_results = pd.DataFrame(eval_results)
merged_df = pd.concat([model_outputs, eval_results], axis=1)

merged_df.to_csv("final_results.csv", index=False, encoding="utf-8-sig")