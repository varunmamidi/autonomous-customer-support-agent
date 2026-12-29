from pprint import pprint

from session_manager import (
    create_session_agent,
    create_session_id,
    ask_agent
)

agent = create_session_agent()

session_id = create_session_id()

response = ask_agent(
    agent,
    "Check order ORD1005 and explain the return policy",
    session_id
)

print("\n--- Assistant Response ---")

print(response["output"])

print("\n--- Execution Metrics ---")

pprint(response["metrics"])

print("\n--- Tool Execution Details ---")

for action, result in response["intermediate_steps"]:

    print("Tool:", action.tool)

    print("Input:", action.tool_input)

    print("Result:", result)