from PIL import Image
from dataclasses import dataclass
from os import listdir
import json
from json import JSONDecodeError

CARD_IMAGE_PATH = "Images/Cards/"
SPECIAL_FOLDER = "Special"
CARD_FOLDER = "UNO"

BLACK_CARD_NAME = "black"
BLACK_PLUSFOUR_CARD_NAME = "blackplusfour"


@dataclass
class CardType:
    BLACK = "bla"
    PLUS = "plus"
    PLUSTWO = "plustwo"
    PLUSFOUR = "plusfour"
    REVERSE = "reverse"
    STOP = "stop"
    SEVEN = "7"
    ZERO = "0"

    # Not types
    RED = "red"
    YELLOW = "yel"
    BLUE = "blu"
    GREEN = "gre"

    ALL = [BLACK, PLUSTWO, PLUSFOUR, REVERSE, STOP, SEVEN, ZERO]

    @classmethod
    def get_type(cls, card_name: str) -> str:
        for type in cls.ALL:
            if type in card_name:
                return type
        return ""


class Card:
    card_pic: Image.Image
    name: str
    card_type: str
    color: str
    symbol: str
    is_plus: bool
    is_special: bool

    def __init__(self, metadata: str):
        try:
            name = json.loads(metadata)
        except JSONDecodeError:
            name = metadata
        special = is_special_card(name)
        if special:
            folder = SPECIAL_FOLDER
            extension = ".jpeg"
        else:
            folder = CARD_FOLDER
            extension = ".png"
        # The name is either the file name, or just the card name. Process accordingly
        if "." in name:
            filename = name
            self.name = name.split(".")[0]
        else:
            filename = name + extension
            self.name = name
        card_pic = Image.open(f"{CARD_IMAGE_PATH}{folder}/" + filename)
        self.card_pic = card_pic.resize((117, 183), Image.Resampling.LANCZOS)
        self.card_type = CardType.get_type(name)
        self.color = self.name[:3]
        self.symbol = self.name[3:]
        self.is_special = special
        # We have a plustwo or a plusfour, both of which are also plus.
        # Black is assigned first as a type, so this is an additional check
        self.is_plus = CardType.PLUS in self.name

    def __str__(self) -> str:
        return "Card: " + self.name

    def __repr__(self) -> str:
        return self.name

    def __eq__(self, value: "Card") -> bool:
        return self.name == value.name

    def type_is(self, type: str) -> bool:
        black_plus = self.card_type == CardType.BLACK and self.is_plus
        if type == CardType.PLUSFOUR:
            return black_plus or self.card_type == type
        return self.card_type == type

    def to_json(self) -> str:
        return self.name


def is_special_card(name: str) -> bool:
    # If an image with this name exists in the special folder, it's a special card
    # Assume all special cards are jpegs
    files = listdir(f"{CARD_IMAGE_PATH}{SPECIAL_FOLDER}")
    return f"{name}.jpeg" in files
