import time
import logging

from functools import wraps


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


class TemporaryServiceError(Exception):
    pass


def retry(max_attempts=3, delay=1):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):

                try:
                    return func(*args, **kwargs)

                except (TemporaryServiceError, TimeoutError) as error:

                    logger.warning(
                        "%s failed. Attempt %s/%s: %s",
                        func.__name__,
                        attempt,
                        max_attempts,
                        error
                    )

                    if attempt == max_attempts:
                        raise

                    time.sleep(delay)

        return wrapper

    return decorator