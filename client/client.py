from tkinter import Tk
from socket import socket, AF_INET, SOCK_STREAM
import logging
from tools.message_processor import Message
from tools.message_utils import EmptyMessageError, MessageProcessingError
from threading import Thread
import queue
import sys
from tools.logmanager import setup_logger
from client.game_ui import GameUI
from random import randint
from tkinter.simpledialog import askstring
import argparse
import tools.utils as utils

log = logging.getLogger(__name__)


class Client:
    def __init__(self, conditions: argparse.Namespace):
        self.local = conditions.localhost
        self.sentient = conditions.sentient
        self.human = conditions.human

        # Get the player's name and connection information
        self.host, self.port, self.name = self.get_player_info()

        setup_logger(log, self.name.lower(), conditions.localhost)
        log.info(f"Host: {self.host}, port: {self.port}, name: {self.name}")

        self.root = self.create_window()
        self.connect_to_server()

    def get_player_info(self) -> tuple[str, int, str]:
        if not self.sentient:
            # Create and hide a tiny root for the popup to appear properly
            small_window = Tk()
            small_window.withdraw()
            address = None
            if not self.local:
                address, name = self.get_input()
            else:
                name = f"default-{randint(0, 1000)}"
            small_window.destroy()
            if address:
                host, port = address.split()
            else:
                # If the address is empty, just use defaults. Useful for local testing
                host, port = "localhost", 44444

            if not name:
                name = f"default-{randint(0, 1000)}"
        else:
            host, port = "localhost", 44444
            name = "Not-a-robot"
        try:
            port = int(port)
        except ValueError:
            log.critical(f"Couldn't convert port {port} to an integer - please try again!")
            sys.exit(1)
        return host, port, name

    def get_input(self):
        address = None
        if not self.human:
            address = askstring(
                "Address",
                'Paste the "CONNECT TO" information you see on the server: \n'
                "(ipaddress, then space, then port number, without quotes"
                " - e.g. 'X.X.X.X 1234'):",
            )
            name = askstring("Name", "What's your name?")
        else:
            name = self.human
        return address, name

    def create_window(self) -> Tk:
        root = Tk()
        root.configure(bg="white")

        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        root.geometry(f"{screen_width}x{screen_height}")
        return root

    def connect_to_server(self):
        self.sock = socket(AF_INET, SOCK_STREAM)
        try:
            self.sock.connect((self.host, self.port))
            self.sock.send(self.name.encode("utf-8"))
            log.info(
                "Connected to server. Waiting for other players to connect before we can show you "
                "your cards!"
            )
        except Exception as e:
            log.critical(f"Error connecting to server: {e}")
            sys.exit(1)

    def start_game(self):
        init, _ = self.sock.recvfrom(1000)
        try:
            message = Message.parse_message(init, log)
            log.debug(f"Received initial message: {message}")
            utils.title_window(self.root, message.whoami, message.players)
            q = queue.Queue()
            all_points: dict[str, int] = {
                p: number for p, number in zip(message.players, [0] * len(message.other_left))
            }
            if self.sentient:
                log.critical("Currently not supported")
                sys.exit(1)
                # window = Player(root, q, message, sock, all_points)
                # root.withdraw()
            else:
                window = GameUI(self.root, message, q, self.sock, all_points, log, self.local)
            window.start_config(message)
            thread = Thread(target=window.game_logic.receive)
            thread.start()
            window.check_periodically()
            window.mainloop()
        except (EmptyMessageError, MessageProcessingError):
            log.critical("Error decoding the response from the server")
            sys.exit(1)
