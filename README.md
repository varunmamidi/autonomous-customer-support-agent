
# Assignment 3 - Autonomous Customer Support Agent

## Project Overview

An autonomous AI-powered customer support agent built
using Python, LangChain, Groq, ChromaDB and Streamlit.

The agent understands customer queries, dynamically
selects appropriate tools, executes single or multiple
tools, maintains conversation context and generates
responses based on retrieved support information.

## Technologies Used

- Python 3.11 (target version)
- LangChain 0.3.27 (target version)
- Groq
- Qwen model configured through environment variables
- ChromaDB
- HuggingFace Embeddings
- Sentence Transformers
- Streamlit
- LangSmith
- Pydantic
- JSON
- Python unittest

Verify the installed Python and LangChain versions
before submission.

## LangChain Concepts Used

- Custom tools using @tool
- Tool schemas and descriptions
- ReAct-style agent behaviour
- AgentExecutor
- ChatPromptTemplate
- MessagesPlaceholder
- Autonomous tool selection
- Multi-tool execution
- Conversation memory
- RunnableWithMessageHistory
- Session management
- Semantic search and RAG
- Callback handlers
- Streaming events
- LangSmith tracing

## Agent Architecture

Customer
    |
Streamlit Frontend
    |
Session Manager
    |
Conversation Memory
    |
AgentExecutor + Groq LLM
    |
Autonomous Tool Selection
    |
    |-- Order Status Tool
    |-- Product Search Tool
    |-- FAQ Search Tool
    |-- Return Policy Tool
    |
Tool Results
    |
Final Response
    |
Streamlit UI

Callbacks and LangSmith monitor agent execution.

## Available Tools

### 1. Order Status Tool

Retrieves order information from orders.json.

Supports valid, invalid, missing and unknown order IDs.

### 2. Product Search Tool

Searches products.json using product names, categories,
features, price ranges and availability.

### 3. FAQ Search Tool

Uses ChromaDB semantic search to retrieve relevant
answers from the FAQ knowledge base.

### 4. Return Policy Tool

Retrieves return eligibility, return periods and
refund timelines from the return policy knowledge base.

## Project Structure

    customer-support-agent/
    ├── data/
    ├── tools/
    ├── prompts/
    ├── evidence/
    ├── app.py
    ├── agent.py
    ├── memory.py
    ├── session_manager.py
    ├── vector_store.py
    ├── resilience.py
    ├── callbacks.py
    ├── utils.py
    ├── test_*.py
    ├── README.md
    ├── agent_strategy.md
    ├── test_log.md
    ├── requirements.txt
    └── .env.example

## Installation

Create a virtual environment:

    python -m venv .venv

Activate on Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Verify dependencies:

    python -m pip check

## Environment Configuration

Copy .env.example to .env.

Configure the following variables:

    GROQ_API_KEY=your_groq_api_key
    GROQ_MODEL=qwen/qwen3.8-27b
    LANGSMITH_TRACING=true
    LANGSMITH_API_KEY=your_langsmith_api_key
    LANGSMITH_PROJECT=customer-support-agent

The configured Groq model must support native tool
calling and be available to the user's Groq account.

Never commit the actual .env file.

## Embedding Model

The application uses:

    sentence-transformers/all-MiniLM-L6-v2

The model generates embeddings for FAQ and return
policy documents.

The first execution may download the embedding model.

## Initialize ChromaDB

    python vector_store.py

This creates persistent vector collections for FAQ
documents and return policies.

## Run the Application

    streamlit run app.py

Open:

    http://localhost:8501

For terminal-based testing:

    python test_agent.py

## Conversation Memory

The application uses InMemoryChatMessageHistory
and RunnableWithMessageHistory.

Each session has a unique session ID and independent
conversation history.

Streamlit session state maintains displayed messages.

New Chat creates a new session.
Clear Chat clears the current conversation.

## Retry and Error Handling

Temporary tool failures are retried up to two times
after the initial attempt.

Invalid inputs and unknown records are not retried.

Agent configuration:

- Maximum iterations: 5
- Agent execution time budget: 60 seconds
- Groq request timeout configuration: 30 seconds
- Groq SDK maximum retries: 2

Fallback responses are provided when execution fails.

The execution time budget is not a strict wall-clock
timeout for synchronous operations.

## Streaming

The application consumes LangChain asynchronous
execution events using astream_events().

Tool execution status is displayed live.

The final assistant response is buffered to avoid
displaying intermediate tool-selection content.

Buffered UI streaming progressively displays the
completed response.

## Observability

Custom callbacks monitor:

- LLM calls
- Tool calls
- Execution time
- Token usage when available
- Errors and unsuccessful tool responses

LangSmith provides execution traces, tool inputs,
tool outputs and latency information.

## Example Customer Queries

- Where is order ORD1005?
- When will it arrive?
- Find wireless headphones under 5000.
- Do you accept UPI?
- Can I return opened electronics?
- How long does a refund take?
- Check ORD1005 and explain the return policy.

## Testing

Run:

    python test_tools.py
    python test_vector_store.py
    python -m unittest test_resilience -v
    python test_callbacks.py
    python test_agent.py

Actual test results are documented in test_log.md.

## Known Limitations

- Uses fictional customer-support data.
- Conversation history is stored in memory.
- History does not survive application restarts.
- No production authentication or authorization.
- Semantic search threshold requires tuning.
- Token usage depends on provider metadata.
- Final answer display uses buffered streaming.
- Model behaviour may vary between requests.
- No real payment or order modification functionality.

## Security

API keys are stored using environment variables.

Only mock data is used.

Real customer information, passwords, payment
credentials and authentication tokens must not be
submitted to the application.

## Author

Varun Mamidi