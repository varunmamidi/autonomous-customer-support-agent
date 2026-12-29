import unittest

from unittest.mock import patch

from resilience import TemporaryServiceError
from tools.order_status import check_order_status


class TestResilience(unittest.TestCase):

    @patch("resilience.time.sleep")
    @patch("tools.order_status.load_json")
    def test_temporary_failure(self, mock_load, mock_sleep):

        mock_load.side_effect = [
            TemporaryServiceError("Temporary failure"),
            [
                {
                    "order_id": "ORD1005",
                    "status": "Shipped"
                }
            ]
        ]

        result = check_order_status.invoke({
            "order_id": "ORD1005"
        })

        self.assertTrue(result["success"])
        self.assertEqual(mock_load.call_count, 2)

        print("\nTemporary failure recovered:", result)


    @patch("resilience.time.sleep")
    @patch("tools.order_status.load_json")
    def test_permanent_failure(self, mock_load, mock_sleep):

        mock_load.side_effect = TemporaryServiceError(
            "Service unavailable"
        )

        result = check_order_status.invoke({
            "order_id": "ORD1005"
        })

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_code"],
            "SERVICE_UNAVAILABLE"
        )

        self.assertEqual(mock_load.call_count, 3)

        print("\nFallback response:", result)


    @patch("tools.order_status.load_json")
    def test_invalid_order(self, mock_load):

        result = check_order_status.invoke({
            "order_id": "ABC123"
        })

        self.assertFalse(result["success"])
        self.assertEqual(
            result["error_code"],
            "INVALID_ORDER_ID"
        )

        mock_load.assert_not_called()


    def test_missing_order_id(self):

        result = check_order_status.invoke({})

        self.assertEqual(
            result["error_code"],
            "MISSING_ORDER_ID"
        )


    @patch("tools.order_status.load_json")
    def test_unknown_order(self, mock_load):

        mock_load.return_value = []

        result = check_order_status.invoke({
            "order_id": "ORD9999"
        })

        self.assertEqual(
            result["error_code"],
            "ORDER_NOT_FOUND"
        )

        mock_load.assert_called_once()


if __name__ == "__main__":

    unittest.main()