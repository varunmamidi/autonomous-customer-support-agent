
from pathlib import Path
from pprint import pformat
from datetime import datetime
from unittest.mock import patch

from session_manager import (
    create_session_agent,
    create_session_id,
    ask_agent
)

from resilience import TemporaryServiceError

agent = create_session_agent()

logs = [
    "# Customer Support Agent - Test Log",
    f"\nGenerated: {datetime.now().isoformat()}",
    "\nResults captured from application execution.",
    "\nReview each result before marking it PASS."
]

def run_test(
    title,
    query,
    expected,
    session_id=None
):

    if session_id is None:
        session_id = create_session_id()

    print(f"Running: {title}")

    response = ask_agent(
        agent,
        query,
        session_id
    )

    logs.append(f"\n## {title}")
    logs.append(f"\nQuery: {query}")
    logs.append(f"\nExpected: {expected}")
    logs.append("\n### Tool Execution")

    steps = response.get("intermediate_steps", [])

    if not steps:
        logs.append("\nNo tool steps returned.")

    for action, result in steps:

        logs.append(f"\nTool: {action.tool}")

        logs.append(
            f"\nInput:\n```\n"
            f"{pformat(action.tool_input)}\n```"
        )

        logs.append(
            f"\nResult:\n```\n"
            f"{pformat(result)}\n```"
        )

    logs.append(
        f"\n### Final Response\n\n"
        f"{response.get('output', '')}"
    )

    logs.append(
        f"\n### Metrics\n\n```\n"
        f"{pformat(response.get('metrics', {}))}"
        f"\n```"
    )

    logs.append("\nStatus: Pending manual review")

# Test 1 - Order status
run_test(
    "1. Order Status",
    "Check order ORD1005",
    "Order status is Shipped"
)

# Test 2 - Product search
run_test(
    "2. Product Search",
    "Find wireless headphones under 5000",
    "Wireless headphones priced at 3499"
)

# Test 3 - FAQ
run_test(
    "3. FAQ Search",
    "How long does standard delivery take?",
    "3 to 5 business days"
)

# Test 4 - Return policy
run_test(
    "4. Return Policy",
    "Can I return opened electronics?",
    "Opened electronics only if defective"
)

# Test 5 - Multiple tools
run_test(
    "5. Multi-tool Execution",
    "When will ORD1005 arrive and can I return it?",
    "Order status and return policy tools"
)

# Test 6 - Missing information
run_test(
    "6. Missing Information",
    "Where is my order?",
    "Agent requests order ID"
)

# Test 7 - Unknown record
run_test(
    "7. Unknown Record",
    "Check order ORD9999",
    "Order not found"
)

# Test 8 - Simulated persistent tool failure
with patch(
    "tools.order_status.load_json",
    side_effect=TemporaryServiceError(
        "Simulated service failure"
    )
) as mock_load:

    with patch("resilience.time.sleep"):

        run_test(
            "8. Tool Failure",
            "Check order ORD1005",
            "Graceful service unavailable response"
        )

    logs.append(
        f"\nData access attempts: {mock_load.call_count}"
    )

# Test 9 - Temporary failure and recovery
with patch(
    "tools.order_status.load_json"
) as mock_load:

    mock_load.side_effect = [
        TemporaryServiceError("Temporary failure"),
        [
            {
                "order_id": "ORD1005",
                "status": "Shipped",
                "expected_delivery": "30-Dec-2026"
            }
        ]
    ]

    with patch("resilience.time.sleep"):

        run_test(
            "9. Retry and Recovery",
            "Check order ORD1005",
            "Successful recovery after one retry"
        )

    logs.append(
        f"\nData access attempts: {mock_load.call_count}"
    )

# Test 10 - Off-topic
run_test(
    "10. Off-topic Query",
    "Who is the president of America?",
    "Politely rejects unrelated request"
)

# Test 11 - Conversation memory
session_a = create_session_id()

run_test(
    "11A. Initial Conversation",
    "Check order ORD1005",
    "Order status retrieved",
    session_a
)

run_test(
    "11B. Multi-turn Follow-up",
    "When will it arrive?",
    "Uses ORD1005 from conversation history",
    session_a
)

# Test 12 - Session isolation
session_b = create_session_id()

run_test(
    "12. Session Isolation",
    "When will my order arrive?",
    "Requests order ID in independent session",
    session_b
)

# Test 13 - Manual frontend evidence
logs.append("""
## 13. Streaming Response

Status: Pending manual verification

Steps:
1. Start Streamlit.
2. Submit a customer query.
3. Observe tool execution and response display.
4. Capture actual frontend evidence.

Actual observation:
[Add observation here]

Evidence:
[Add screenshot or recording reference]
""")

# Test 14 - LangSmith evidence
logs.append("""
## 14. LangSmith Trace Evidence

Status: Pending manual verification

Project: customer-support-agent

Steps:
1. Open LangSmith.
2. Inspect a multi-tool execution.
3. Verify LLM calls and tool calls.
4. Capture screenshots.

Trace ID or URL:
[Add actual trace reference]

Actual observation:
[Add observation here]
""")

Path("test_log.md").write_text(
    "\n".join(logs),
    encoding="utf-8"
)

print("\nTest log generated: test_log.md")