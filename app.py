import asyncio
import time

import streamlit as st

from session_manager import (
    create_session_agent,
    create_session_id
)

from memory import chat_memory
from resilience import logger
from callbacks import SupportCallbackHandler
from langchain_core.messages import AIMessage

# 1. Page Configuration
st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="wide"
)


# 2. Initialize Session State
if "session_id" not in st.session_state:
    st.session_state.session_id = create_session_id()

if "agent" not in st.session_state:
    st.session_state.agent = create_session_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []



# 3. Display Tool Execution Details
def display_tools(tools):

    if not tools:
        return

    with st.expander("🔧 Tool Execution Details"):

        for index, tool in enumerate(tools, start=1):

            st.markdown(
                f"**Tool {index}: {tool['name']}**"
            )

            st.write("Input:")
            st.write(tool["input"])

            st.write("Result:")
            st.write(tool["result"])

            st.divider()


# 4. Display Execution Metrics
def display_metrics(metrics):

    if not metrics:
        return

    with st.expander("📊 Execution Metrics"):

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "LLM Calls",
            metrics.get("llm_calls", 0)
        )

        col2.metric(
            "Tool Calls",
            metrics.get("tool_calls", 0)
        )

        col3.metric(
            "Errors",
            metrics.get("errors", 0)
        )

        col4, col5 = st.columns(2)

        tokens = metrics.get("total_tokens", 0)

        col4.metric(
            "Total Tokens",
            tokens if tokens else "Unavailable"
        )

        col5.metric(
            "Execution Time",
            f"{metrics.get('execution_time', 0)} sec"
        )



# 5. Sidebar
with st.sidebar:

    st.title("🤖 Customer Support")

    if st.button(
        "➕ New Chat",
        use_container_width=True
    ):

        st.session_state.session_id = create_session_id()

        st.session_state.messages = []

        st.rerun()

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        chat_memory.clear_history(
            st.session_state.session_id
        )

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.caption("Current Session ID")

    st.code(st.session_state.session_id)

    st.divider()

    st.subheader("Available Tools")

    st.write("📦 Order Status")
    st.write("🛒 Product Search")
    st.write("🔍 FAQ Search")
    st.write("↩️ Return Policy")

    st.divider()

    st.subheader("Example Questions")

    st.write("• Where is my order ORD1005?")
    st.write("• Find headphones under 5000")
    st.write("• Do you accept UPI?")
    st.write("• How long does a refund take?")

    st.divider()

    st.caption(
        "Powered by Groq, LangChain and ChromaDB"
    )



# 6. Main Page

st.title("🤖 AI Customer Support Agent")

st.caption(
    "Groq | LangChain | ChromaDB | Streamlit | LangSmith"
)

if not st.session_state.messages:

    st.info(
        "Welcome! Ask me about your orders, products, "
        "frequently asked questions or return policies."
    )


# 7. Display Previous Conversation

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        display_tools(
            message.get("tools", [])
        )

        display_metrics(
            message.get("metrics", {})
        )



# 8. Stream Agent Execution

async def stream_agent(query, placeholder, status):

    callback = SupportCallbackHandler()

    start = time.perf_counter()

    final_response = ""

    executed_tools = []

    model_chunks = {}

    try:

        async for event in st.session_state.agent.astream_events(
            {"input": query},
            config={
                "configurable": {
                    "session_id": st.session_state.session_id
                },
                "callbacks": [callback],
                "run_name": "CustomerSupportAgent",
                "tags": [
                    "streamlit",
                    "customer-support"
                ]
            },
            version="v2"
        ):

            event_type = event["event"]

            run_id = event["run_id"]

            # LLM execution started
            if event_type == "on_chat_model_start":

                model_chunks[run_id] = ""

                status.info(
                    "🤖 Processing your request..."
                )

            # Tool execution started
            elif event_type == "on_tool_start":

                status.info(
                    f"🔧 Executing {event['name']}..."
                )

            # Tool execution completed
            elif event_type == "on_tool_end":

                tool_data = event["data"]

                executed_tools.append({
                    "name": event["name"],
                    "input": tool_data.get("input"),
                    "result": tool_data.get("output")
                })

                status.info(
                    "Processing tool results..."
                )

            # Receive incremental model output
            elif event_type == "on_chat_model_stream":

                chunk = event["data"]["chunk"]

                if (
                    isinstance(chunk.content, str)
                    and chunk.content
                    and not getattr(
                        chunk, "tool_call_chunks", []
                    )
                ):

                    model_chunks[run_id] = (
                        model_chunks.get(run_id, "")
                        + chunk.content
                    )

            # Display completed model response only
            # when the model is not requesting tools
            elif event_type == "on_chat_model_end":

                model_output = event["data"].get("output")

                if isinstance(model_output, AIMessage):

                    if not model_output.tool_calls:

                        text = model_output.content

                        if isinstance(text, str) and text:

                            placeholder.write_stream(
                                word + " "
                                for word in text.split()
                            )

                model_chunks.pop(run_id, None)

            # Retrieve authoritative final agent output
            elif (
                event_type == "on_chain_end"
                and not event.get("parent_ids")
            ):

                output = event["data"].get("output")

                if isinstance(output, dict):

                    final_response = output.get(
                        "output", ""
                    )

        # Validate final response
        if not final_response:

            final_response = (
                "I couldn't complete your request. "
                "Please try again."
            )

        # Handle AgentExecutor stopping limits
        if final_response.startswith(
            "Agent stopped due to"
        ):

            final_response = (
                "I couldn't complete your request within "
                "the execution limit. Please try a simpler "
                "question or try again later."
            )

    except Exception:

        logger.exception(
            "Streamlit agent execution failed"
        )

        final_response = (
            "Our support service is temporarily "
            "unavailable. Please try again later."
        )

    finally:

        status.empty()

    # Collect execution metrics
    metrics = callback.get_metrics()

    metrics["execution_time"] = round(
        time.perf_counter() - start,
        3
    )

    # Display final response
    placeholder.markdown(final_response)

    return (
        final_response,
        executed_tools,
        metrics
    )



# 9. Accept Customer Input

query = st.chat_input(
    "Ask about orders, products or return policies..."
)


if query and query.strip():

    query = query.strip()

    # Store customer message
    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    # Display customer message
    with st.chat_message("user"):

        st.markdown(query)

    # Generate assistant response
    with st.chat_message("assistant"):

        status = st.empty()

        placeholder = st.empty()

        status.info(
            "Processing your request..."
        )

        executed_tools = []

        metrics = {}

        try:

            response, executed_tools, metrics = asyncio.run(
                stream_agent(
                    query,
                    placeholder,
                    status
                )
            )

        except Exception:

            logger.exception(
                "Unable to execute agent"
            )

            response = (
                "Something went wrong. "
                "Please try again later."
            )

            status.empty()

            placeholder.markdown(response)

        # Display tool details
        display_tools(executed_tools)

        # Display execution metrics
        display_metrics(metrics)

    # Store assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "tools": executed_tools,
        "metrics": metrics
    })
