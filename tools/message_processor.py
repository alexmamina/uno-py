from tools.game_classes import ChallengeReason, Stage, Modes
from typing import Any, Optional
from logging import Logger
from tools.card import Card
from dataclasses import dataclass, field
from tools.message_utils import parse_json, EmptyMessageError, MessageProcessingError


@dataclass
class Message:
    stage: Stage
    current_player: str = ""
    padding: str = ""
    modes: Modes = field(default_factory=lambda: Modes())
    played: Optional[Card] = None
    players: list[str] = field(default_factory=lambda: [])
    pile: list[str] = field(default_factory=lambda: [])
    num_left: int = 0
    other_left: dict[str, int] = field(default_factory=lambda: {})
    is_reversed: bool = False
    whoami: str = ""
    wild: bool = False
    counter: int = 0
    hand: list[str] = field(default_factory=lambda: [])
    said_uno: bool = False
    swapwith: str = ""
    challenge_reason: Optional[ChallengeReason] = None
    to_take: bool = False  # only on showing points: final to take
    taken: bool = False
    points: int = 0
    total: dict[str, int] = field(default_factory=lambda: {})
    winner: str = ""
    end: bool = False
    from_player: str = ""
    num_taken_from_pile: int = 0

    def converted_type(self, obj: Any) -> Any:
        # Custom types or lists of custom types: return to_json(), otherwise the object itself
        if type(obj) in [Modes, Card]:
            return obj.to_json()
        return obj

    def non_empty_self(self) -> dict[str, Any]:
        dict_self = self.__dict__
        return {k: v for k, v in dict_self.items() if v}

    def to_json(self) -> dict[str, Any]:
        # Only construct a message with filled in parameters
        non_empty_values = self.non_empty_self()
        encoded_values = {k: self.converted_type(v) for k, v in non_empty_values.items()}
        return encoded_values

    def __str__(self) -> str:
        non_empty_values = self.non_empty_self()
        sorted_values = {k: non_empty_values[k] for k in sorted(non_empty_values.keys())}
        return str(sorted_values)

    @classmethod
    def parse_message(cls, data: bytes, log: Logger) -> "Message":
        dec_json = data.decode("utf-8")
        if len(dec_json) == 0:
            raise EmptyMessageError
        if len(dec_json) < 700:
            log.warning(f"The message is short: {dec_json}, length: {len(dec_json)}")
        try:
            parsed_msg = parse_json(dec_json)
        except MessageProcessingError as e:
            raise MessageProcessingError(f"Unrecoverable error: {e}")
        return Message.from_dict(parsed_msg)

    @classmethod
    def from_dict(cls, message: dict[str, Any]) -> "Message":
        if isinstance(message.get("modes", ""), str):
            modes = Modes.from_string(message.get("modes", ""))
        else:
            modes = Modes.from_json(message.get("modes", '{}'))
        return Message(
            stage=Stage(int(message["stage"])),
            current_player=message.get("current_player", ""),
            padding="",
            modes=modes,
            played=Card(message.get("played", "")) if message.get("played") else None,
            players=message.get("players", []),
            pile=message.get("pile", []),
            num_left=message.get("num_left", 0),
            other_left=message.get("other_left", {}),
            is_reversed=message.get("is_reversed", False),
            whoami=message.get("whoami", ""),
            wild=message.get("wild", False),
            counter=message.get("counter", 0),
            hand=message.get("hand", []),
            said_uno=message.get("said_uno", False),
            swapwith=message.get("swapwith", ""),
            challenge_reason=message.get("challenge_reason"),
            to_take=message.get("to_take", False),
            taken=message.get("taken", False),
            points=message.get("points", 0),
            total=message.get("total", {}),
            winner=message.get("winner", ""),
            end=message.get("end", False),
            from_player=message.get("from_player", ""),
            num_taken_from_pile=message.get("num_taken_from_pile", 0),
        )
