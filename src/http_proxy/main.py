import logging
import socketserver

logging.basicConfig(level=logging.DEBUG, format="[%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


class MyTCPHandler(socketserver.BaseRequestHandler):
    """
    It is instantiated once per connection to the server, and must
    override the handle() method to implement communication to the client.
    """

    def handle(self):
        logger.debug("TCP Handler")
        logger.info(f"connection received from {self.client_address[0]}")
        pieces = [b""]
        total = 0
        while b"\n" not in pieces[-1] and total < 10000:
            pieces.append(self.request.recv(2000))
            total += len(pieces[-1])
        self.data = b"".join(pieces)

        # TODO: change this
        self.host = self.data.decode("utf-8").split()[1].split(":")[0]
        logger.debug(f"client sent: {self.data}")
        logger.debug(f"client wants to connect to: {self.host}")

        # self.request.sendall(self.data)


def main() -> None:
    HOST, PORT = "localhost", 10000
    with socketserver.TCPServer((HOST, PORT), MyTCPHandler) as server:
        logger.info("server initiated")
        server.serve_forever()
