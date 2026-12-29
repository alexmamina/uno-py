import argparse
from client.client import Client

parser = argparse.ArgumentParser(
    usage="No flags - play multiplayer. Add flags to play alone (temporarily deprecated)"
)
parser.add_argument(
    "--sentient", action="store_true", help="add this flag to start a robot's side client"
)
parser.add_argument(
    "--human", type=str, help="use this flag followed by your name to start a game against a robot"
)
parser.add_argument(
    "--localhost",
    action="store_true",
    help="use this flag to skip some init-game pop ups for faster testing",
)


if __name__ == "__main__":
    conditions = parser.parse_args()
    client = Client(conditions)
    client.start_game()
