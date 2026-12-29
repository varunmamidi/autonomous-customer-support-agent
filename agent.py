import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import (
    AgentExecutor,
    create_tool_calling_agent
)
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)

from tools.order_status import check_order_status
from tools.product_search import search_products
from tools.faq_search import search_faq
from tools.return_policy import search_return_policy

from utils import BASE_DIR

load_dotenv()

def create_agent_executor():

    # 1. Initialize LLM
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL"),
        temperature=0,
        max_retries=2,
        timeout=30,
        streaming=True
    )

    # 2. Register available tools
    tools = [
        check_order_status,
        search_products,
        search_faq,
        search_return_policy
    ]

    # 3. Load system prompt
    system_prompt = (
        BASE_DIR / "prompts" / "agent_prompt.txt"
    ).read_text(encoding="utf-8")

    # 4. Create prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),

        MessagesPlaceholder(
            variable_name="chat_history",
            optional=True
        ),

        ("human", "{input}"),

        MessagesPlaceholder(
            variable_name="agent_scratchpad"
        )
    ])
    # 5. Create agent
    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )

    # 6. Create AgentExecutor
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        max_iterations=5,
        max_execution_time=60,
        handle_parsing_errors=True,
        early_stopping_method="force",
        return_intermediate_steps=True
    )

    return executor