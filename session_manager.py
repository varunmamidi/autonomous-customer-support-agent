from uuid import uuid4

from langchain_core.runnables.history import (
    RunnableWithMessageHistory
)

from agent import create_agent_executor
from memory import chat_memory

import time

from callbacks import SupportCallbackHandler


def create_session_id() -> str:

    return str(uuid4())


def create_session_agent():

    executor = create_agent_executor()

    return RunnableWithMessageHistory(
        executor,
        chat_memory.get_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="output"
    )


from resilience import logger



def ask_agent(agent, query: str, session_id: str):

    callback = SupportCallbackHandler()

    start = time.perf_counter()

    if not query.strip():

        return {
            "output": "Please enter your question.",
            "intermediate_steps": [],
            "metrics": callback.get_metrics()
        }

    try:

        response = agent.invoke(
            {"input": query},
            config={
                "configurable": {
                    "session_id": session_id
                },
                "callbacks": [callback],
                "run_name": "CustomerSupportAgent"
            }
        )

    except Exception:

        logger.exception("Agent execution failed")

        response = {
            "output": (
                "Our support service is temporarily "
                "unavailable. Please try again later."
            ),
            "intermediate_steps": []
        }

    response["metrics"] = callback.get_metrics()

    response["metrics"]["execution_time"] = round(
        time.perf_counter() - start, 3
    )

    return response