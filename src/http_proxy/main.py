import logging
import socketserver
from http.server import BaseHTTPRequestHandler
from io import BytesIO

import urllib3

logging.basicConfig(level=logging.DEBUG, format="[%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


class HTTPRequest(BaseHTTPRequestHandler):
    def __init__(self, request_text, client_address):
        self.rfile = BytesIO(request_text)
        self.client_address = client_address
        self.raw_requestline = self.rfile.readline()
        self.error_code = self.error_message = None
        self.parse_request()

    def send_error(self, code, message=None, explain=None):
        self.error_code = code
        self.error_message = message


def craft_http_response(
    version: str, status: int, reason: str, headers: dict[str, str], body: bytes
) -> bytes:
    payload = bytes(f"{version} {status} {reason}\r\n", "utf-8")
    for k, v in headers.items():
        payload += bytes(f"{k}: {v}\r\n", "utf-8")
    payload += b"\r\n"
    payload += body
    payload += b"\r\n"
    logger.debug(f"{ payload.decode() = }")
    return payload


class MyTCPHandler(socketserver.BaseRequestHandler):
    """
    It is instantiated once per connection to the server, and must
    override the handle() method to implement communication to the client.
    """

    def handle(self):
        logger.debug("TCP Handler")
        logger.info(f"connection received from {self.client_address[0]}")
        self.raw_request = self.request.recv(2048)
        self.parsed_request = HTTPRequest(self.raw_request, self.client_address[0])

        logger.debug(f"client sent: {self.raw_request}")
        logger.debug(
            f"client wants to connect to: {self.parsed_request.headers['Host']}"
        )
        logger.debug(f"Client request method: {self.parsed_request.command}")
        logger.debug(f"client wants to access: {self.parsed_request.path}")
        logger.debug(f"client headers: {dict(self.parsed_request.headers)}")

        if self.parsed_request.command == "GET":
            resp = urllib3.request(
                self.parsed_request.command,
                self.parsed_request.path,
                headers=dict(self.parsed_request.headers),
            )
            logger.debug(resp.data)
            resp_payload = craft_http_response(
                resp.version_string,
                resp.status,
                resp.reason,
                dict(resp.headers),
                resp.data,
            )
            self.request.sendall(resp_payload)


def main() -> None:
    HOST, PORT = "localhost", 10000
    with socketserver.TCPServer((HOST, PORT), MyTCPHandler) as server:
        logger.info("server initiated")
        server.serve_forever()
