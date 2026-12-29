from pprint import pprint

from session_manager import create_session_agent
from memory import chat_memory
from session_manager import ask_agent   

agent = create_session_agent()

session_id = "user_101"

print("Customer Support Agent")
print("Commands: exit, history, clear, sessions")
print("Switch session: switch user_102")


while True:

    print(f"\nCurrent Session: {session_id}")

    query = input("Customer: ").strip()

    if not query:
        continue

    if query.lower() == "exit":
        print("Chat ended")
        break

    if query.lower().startswith("switch "):

        new_session = query[7:].strip()

        if new_session:
            session_id = new_session

        continue

    if query.lower() == "clear":

        chat_memory.clear_history(session_id)

        print("Conversation cleared")
        continue

    if query.lower() == "sessions":

        print(chat_memory.get_session_ids())
        continue

    if query.lower() == "history":

        history = chat_memory.get_history(session_id)

        for message in history.messages:

            print(
                message.type,
                ":",
                message.content
            )

        continue

    try:

        response = ask_agent(
            agent,
            query,
            session_id
        )

        print("\n--- Tool Execution ---")

        for action, result in response[
            "intermediate_steps"
        ]:

            print("\nTool:", action.tool)

            print("Input:")
            pprint(action.tool_input)

            print("Result:")
            pprint(result)

        print("\nAssistant:", response["output"])

    except Exception as error:

        print("Error:", type(error).__name__)

        print(
            "Assistant: Support service is "
            "temporarily unavailable."
        )