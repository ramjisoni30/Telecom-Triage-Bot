from langchain.prompts import PromptTemplate

classification_prompt = PromptTemplate(
    input_variables=["text"],
    template="""
Classify the telecom customer query into one of these:
- Network Issue
- Billing Issue
- SIM Problem
- Recharge Issue
- Other

Also classify urgency:
- High
- Medium
- Low

Text: {text}

Return in JSON:
{{
  "category": "",
  "urgency": ""
}}
"""
)

ner_prompt = PromptTemplate(
    input_variables=["text"],
    template="""
Extract key entities from this telecom query:
- phone_number
- date
- issue

Text: {text}

Return JSON:
{{
  "phone_number": "",
  "date": "",
  "issue": ""
}}
"""
)

response_prompt = PromptTemplate(
    input_variables=["text", "category", "urgency"],
    template="""
You are a telecom support agent.

User Query: {text}
Category: {category}
Urgency: {urgency}

Generate a helpful, polite response including:
- apology
- action being taken
- expected resolution

Keep it short.
"""
)