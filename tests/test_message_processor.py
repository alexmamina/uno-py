import unittest
from tools.game_classes import Stage
from tools.message_processor import Message
from tools.message_utils import EmptyMessageError, MessageProcessingError
from tools.card import Card
from typing import Any
import json
from logging import Logger

dummy_log = Logger("")


class Tests(unittest.TestCase):

    def test_skip_empty_fields(self):
        msg = Message(
            stage=Stage.INIT,
            current_player="me",
            padding="a",
            played=Card("blu1"),
            players=["me", "someone else"],
        )
        json_blob = msg.to_json()
        try:
            encoded = json.dumps(json_blob)
        except Exception:
            self.fail("Could not encode message")
        try:
            decoded: dict[str, Any] = json.loads(encoded)
        except Exception:
            self.fail("Could not decode message")
        final_message = Message.from_dict(decoded)
        expected_message = Message(
            stage=Stage.INIT,
            current_player="me",
            played=Card("blu1"),
            players=["me", "someone else"]
        )
        self.assertEqual(
            final_message,
            expected_message,
            f"{final_message} is different from {expected_message}"
        )

    def test_empty_parsing(self):
        with self.assertRaises(EmptyMessageError):
            Message.parse_message(b'', dummy_log)

    def test_normal_and_short_parsing(self):
        blob = b'{"stage": 1, "current_player": "me", "padding": "aaa"}'
        m = Message.parse_message(blob, dummy_log)
        self.assertEqual(m, Message(stage=Stage.INIT, current_player="me"))

    def test_extra_data_success(self):
        blob = b'{"stage": 1, "current_player": "me", "padding": "aaa"}' + b'{"stage": 1, '
        m = Message.parse_message(blob, dummy_log)
        self.assertEqual(m, Message(stage=Stage.INIT, current_player="me"))

    def test_extra_data_raises(self):
        blob = b'{"stage": 1, "current_player": "me", "padding": "aaa"}}' + b'{"stage": 1, '
        with self.assertRaises(MessageProcessingError):
            Message.parse_message(blob, dummy_log)

    def test_unterminated_string(self):
        blob = b'{"stage": 1, "current_player": "me", "padding": "' + b'a' * 700 + b'"'
        with self.assertRaises(MessageProcessingError):
            Message.parse_message(blob, dummy_log)


if __name__ == "__main__":
    unittest.main()
