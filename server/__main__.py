import sys
from server.server import Server

if __name__ == "__main__":
    server = Server(sys.argv)
    server.send_initial_pile()
    server.process_messages_forever()
    server.exit(0)
