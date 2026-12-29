import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from tools.order_status import check_order_status

load_dotenv()

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL"),
    temperature=0
)

llm_with_tools = llm.bind_tools([
    check_order_status
])

response = llm_with_tools.invoke(
    "Use the order status tool to check ORD1005"
)

print(response.tool_calls)