import json
from json import JSONDecodeError
from typing import Any


class MessageProcessingError(Exception):
    pass


class EmptyMessageError(Exception):
    pass


def parse_json(blob: str) -> dict[str, Any]:
    try:
        return json.loads(blob)
    except JSONDecodeError as e:
        if "Unterminated string" in str(e):
            # Message > expected length so doesn't have e.g. a closing " or }
            return parse_single_long_json(blob)
        elif "Extra data" in str(e):
            # Potentially multiple messages in one received block
            return parse_multiple_blobs(blob)
        else:
            raise MessageProcessingError(f"Unknown processing error: {e}")


def parse_single_long_json(msg: str) -> dict[str, Any]:
    blob = {}
    # Assuming the padding takes up a lot of the message, try to drop it and re-parse the initial
    # part of the message
    if "padd" in msg:
        if ', "padd' in msg:
            padding_beginning = ', "padd'
        else:
            padding_beginning = ", 'padd'"
        rest_of_msg = msg.split(padding_beginning)[0]
        proper_msg = rest_of_msg + "}"
        blob = json.loads(proper_msg)
    else:
        raise MessageProcessingError("Could not parse long json")
    return blob


def parse_multiple_blobs(msg: str) -> dict[str, Any]:
    # Assuming that multiple messages arrive with no separator, one will begin right after the first
    # one ends. Split on the edge and re-add the closing bracket we dropped during this split
    msgs = msg.split("}{")
    try:
        return json.loads(msgs[0] + "}")
    except JSONDecodeError:
        raise MessageProcessingError("Could not parse message due to extra data")
