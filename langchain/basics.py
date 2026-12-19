from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

#initialize the llm
llm=ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7
)

#simple call
response=llm.invoke("what is machine learning in one sentence?")
print(response.content)