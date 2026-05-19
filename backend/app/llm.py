from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


load_dotenv()


llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,
    tags=["medical-diagnostic-system"]
).with_config(
    {"run_name": "medical_llm_call"}
)