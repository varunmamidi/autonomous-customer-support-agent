
import time

from langchain_core.callbacks import BaseCallbackHandler
from resilience import logger

class SupportCallbackHandler(BaseCallbackHandler):

    def __init__(self):

        self.start_times = {}

        self.metrics = {
            "llm_calls": 0,
            "tool_calls": 0,
            "errors": 0,
            "total_tokens": 0
        }

    def on_chat_model_start(
        self, serialized, messages, *, run_id, **kwargs
    ):

        self.metrics["llm_calls"] += 1

        self.start_times[run_id] = time.perf_counter()

        logger.info("LLM execution started")

    def on_llm_end(
        self, response, *, run_id, **kwargs
    ):

        duration = self.get_duration(run_id)

        usage = (response.llm_output or {}).get(
            "token_usage", {}
        ) or {}

        total_tokens = usage.get("total_tokens", 0) or 0

        # Fallback for providers that expose usage
        # through the AIMessage instead.
        if not total_tokens:

            for generations in response.generations:

                if generations:

                    message = getattr(
                        generations[0], "message", None
                    )

                    metadata = getattr(
                        message, "usage_metadata", None
                    ) or {}

                    total_tokens += metadata.get(
                        "total_tokens", 0
                    ) or 0

        self.metrics["total_tokens"] += total_tokens

        logger.info(
            "LLM completed in %.3f seconds | Tokens: %s",
            duration,
            total_tokens
        )

    def on_tool_start(
        self, serialized, input_str, *, run_id, **kwargs
    ):

        self.metrics["tool_calls"] += 1

        self.start_times[run_id] = time.perf_counter()

        tool_name = (serialized or {}).get(
            "name", "unknown_tool"
        )

        logger.info(
            "Tool started: %s | Input: %s",
            tool_name,
            input_str
        )

    def on_tool_end(
        self, output, *, run_id, **kwargs
    ):

        duration = self.get_duration(run_id)

        if isinstance(output, dict):
            if output.get("success") is False:
                self.metrics["errors"] += 1

        logger.info(
            "Tool completed in %.3f seconds | Output: %s",
            duration,
            output
        )

    def on_tool_error(
        self, error, *, run_id, **kwargs
    ):

        self.metrics["errors"] += 1

        self.get_duration(run_id)

        logger.error("Tool error: %s", error)

    def on_llm_error(
        self, error, *, run_id, **kwargs
    ):

        self.metrics["errors"] += 1

        self.get_duration(run_id)

        logger.error("LLM error: %s", error)

    def get_duration(self, run_id):

        start = self.start_times.pop(run_id, None)

        if start is None:
            return 0.0

        return time.perf_counter() - start

    def get_metrics(self):

        return self.metrics.copy()