
# Agent Strategy Documentation

## 1. Objective

Build an autonomous customer support agent capable
of selecting and executing appropriate tools based
on customer requests without hardcoded query routing.

## 2. Tool Design

### Order Status Tool

Name: check_order_status

Input:
- order_id: string

Data source:
- data/orders.json

Output:
- success
- data
- error_code when applicable
- message when applicable

Validates order ID format and retrieves order details.

### Product Search Tool

Name: search_products

Input:
- query: string
- min_price: optional float
- max_price: optional float
- availability: optional string

Data source:
- data/products.json

Output:
- success
- count
- data
- error information when applicable

Supports product name, category, feature, price
and availability filtering.

### FAQ Search Tool

Name: search_faq

Input:
- query: string

Data source:
- data/faq.json
- ChromaDB FAQ collection

Output:
- success
- relevant documents
- similarity distance
- error information when applicable

### Return Policy Tool

Name: search_return_policy

Input:
- query: string

Data source:
- data/return_policy.json
- ChromaDB return policy collection

Output:
- success
- relevant policy documents
- similarity distance
- error information when applicable

## 3. Agent Design

The application uses create_tool_calling_agent()
with AgentExecutor.

The agent follows a ReAct-style action-observation
workflow using native LLM tool calling.

It does not use the traditional textual ReAct parser.

Execution workflow:

1. Receive customer query.
2. Load conversation context.
3. Send prompt and available tool schemas to the LLM.
4. LLM determines whether a tool is required.
5. AgentExecutor executes selected tools.
6. Tool results are returned to the LLM.
7. Additional tools are executed when required.
8. Generate the final customer response.
9. Update conversation memory.

Tool selection is performed dynamically by the LLM.

No hardcoded customer-query routing is used.

## 4. AgentExecutor Configuration

- max_iterations = 5
- max_execution_time = 60
- handle_parsing_errors = True
- early_stopping_method = force
- return_intermediate_steps = True

The limits prevent uncontrolled agent execution.

The synchronous execution time budget does not
guarantee interruption of an ongoing tool call.

## 5. Prompt Design

The system prompt is maintained separately in:

    prompts/agent_prompt.txt

ChatPromptTemplate contains:

- System instructions
- Conversation history
- Current customer input
- Agent scratchpad

The prompt defines the agent role, supported scope,
tool usage, clarification rules, fallback behaviour
and response guidelines.

The agent is instructed not to invent unavailable
orders, products, prices or policies.

## 6. Retrieval-Augmented Generation

FAQ and return policy documents are converted into
embeddings using all-MiniLM-L6-v2.

Embeddings are stored in ChromaDB.

Customer queries are converted into embeddings
and compared using cosine distance.

Relevant documents are retrieved and provided to
the LLM through custom tools.

The initial retrieval configuration uses:

- Top K = 2
- Cosine distance threshold = 0.65

The threshold is an experimental configuration.

## 7. Memory and Sessions

Conversation memory uses:

- InMemoryChatMessageHistory
- RunnableWithMessageHistory

Each session has a unique identifier.

The session manager retrieves the history associated
with the current session ID.

Conversation history helps resolve references such
as previous orders and products.

The latest explicitly supplied context takes priority.

The agent retrieves current business information
through tools rather than assuming previous results
are still accurate.

## 8. Robustness

A reusable retry decorator handles selected temporary
service errors and timeout exceptions.

Retry configuration:

- Maximum attempts: 3
- Maximum retries: 2
- Retry delay: 1 second

Invalid inputs and unknown records are not retried.

After retry exhaustion, tools return structured
failure responses.

The agent provides a fallback instead of inventing
missing information.

If one tool fails during a multi-tool request,
successful information can still be returned.

## 9. Streaming

ChatGroq is configured with streaming enabled.

The frontend consumes asynchronous execution events
using astream_events().

Events include:

- on_chat_model_start
- on_chat_model_stream
- on_chat_model_end
- on_tool_start
- on_tool_end
- on_chain_end

Tool execution status is updated live.

Final answer content is buffered before progressive
UI presentation to reduce exposure of intermediate
tool-selection text.

## 10. Callback Handlers

SupportCallbackHandler extends BaseCallbackHandler.

The handler monitors:

- LLM start and completion
- Tool start and completion
- Tool errors
- LLM errors
- Execution duration
- Available token usage

Each customer request receives a separate callback
handler instance.

Metrics are displayed in the Streamlit interface.

## 11. LangSmith Observability

Tracing is configured using environment variables.

LangSmith can capture:

- Agent execution traces
- LLM calls
- Tool calls
- Tool arguments
- Tool results
- Execution latency
- Errors

Actual trace evidence and debugging observations
must be recorded in test_log.md.

## 12. Security

The application uses fictional support data only.

Credentials are loaded from environment variables.

The agent does not request passwords, OTPs,
payment credentials or authentication tokens.

Observable tool execution information is displayed
without exposing private model reasoning.

## 13. Design Decisions

Groq:
Used as the LLM provider.

ChromaDB:
Used for semantic retrieval of support knowledge.

Streamlit:
Selected to simplify frontend development.

JSON:
Used as a lightweight mock business data source.

In-memory history:
Selected to demonstrate session management without
introducing an additional database.

AgentExecutor:
Used to satisfy the mandatory assignment requirement.

## 14. Future Improvements

- Redis or PostgreSQL conversation storage
- Authentication and authorization
- Stronger input and output validation
- Live final-answer token streaming
- Circuit breaker
- Retrieval evaluation
- Automated agent evaluation
- Sensitive data redaction