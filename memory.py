from langchain_core.chat_history import (
    InMemoryChatMessageHistory
)


class ChatMemory:

    def __init__(self):
        self.sessions = {}

    def get_history(self, session_id: str):

        if session_id not in self.sessions:

            self.sessions[session_id] = (
                InMemoryChatMessageHistory()
            )

        return self.sessions[session_id]

    def clear_history(self, session_id: str):

        if session_id in self.sessions:
            self.sessions[session_id].clear()

    def get_session_ids(self):

        return list(self.sessions.keys())


chat_memory = ChatMemory()