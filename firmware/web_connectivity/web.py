import socket
import json

from config.resources import _lock, _edit_lock

MAX_BODY_BYTES = 8192
SOCKET_TIMEOUT_S = 5.0


class WebServer:

    def __init__(self) -> None:
        self.__jfname = "web_data.json"
        self.__webfname = "./web_connectivity/webpage.html"

    def __read_json_unlocked(self) -> dict:
        try:
            with open(self.__jfname, "r") as file:
                data = json.load(file)
                return data if isinstance(data, dict) else {}
        except Exception as e:
            print(f"Error reading from {self.__jfname}: {e}")
            return {}

    def __write_json_unlocked(self, data: dict) -> None:
        try:
            with open(self.__jfname, "w") as file:
                json.dump(data, file)
        except Exception as e:
            print(f"Error writing to {self.__jfname}: {e}")

    def __read_json(self) -> dict:
        with _lock:
            return self.__read_json_unlocked()

    def __update_fields(self, updates: dict) -> None:
        with _lock:
            current_data = self.__read_json_unlocked()
            current_data.update(updates)
            self.__write_json_unlocked(current_data)

    def __replace_json(self, new_data: dict) -> None:
        with _lock:
            self.__write_json_unlocked(new_data)

    def __web_page(self) -> str:
        with open(self.__webfname, "r") as file:
            return file.read()

    @staticmethod
    def _send_response(conn, status: str, content_type: str = "text/plain", body: bytes = b"") -> None:
        header = (
            f"HTTP/1.1 {status}\r\n"
            f"Content-Type: {content_type}\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n\r\n"
        ).encode("utf-8")
        conn.sendall(header)
        if body:
            conn.sendall(body)

    @staticmethod
    def receive_full_request(conn):
        buffer = b""
        while b"\r\n\r\n" not in buffer:
            chunk = conn.recv(1024)
            if not chunk:
                break
            buffer += chunk
            if len(buffer) > MAX_BODY_BYTES:
                raise ValueError("HTTP header too large")

        header_bytes, sep, body_bytes = buffer.partition(b"\r\n\r\n")
        header_str = header_bytes.decode("utf-8")

        content_length = 0
        for line in header_str.split("\r\n"):
            if line.lower().startswith("content-length:"):
                content_length = int(line.split(":", 1)[1].strip())
                break

        if content_length < 0 or content_length > MAX_BODY_BYTES:
            raise ValueError("Content-Length out of bounds")

        while len(body_bytes) < content_length:
            more = conn.recv(content_length - len(body_bytes))
            if not more:
                break
            body_bytes += more

        body_bytes = body_bytes[:content_length] if content_length else body_bytes
        full_request_str = (header_bytes + sep + body_bytes).decode("utf-8")
        body_str = body_bytes.decode("utf-8")
        return full_request_str, body_str

    @staticmethod
    def _parse_request_line(request: str):
        first_line = request.split("\r\n", 1)[0]
        parts = first_line.split(" ")
        if len(parts) < 2:
            return "", ""
        method = parts[0].upper()
        path = parts[1].split("?", 1)[0]
        return method, path

    def _serve_static(self, conn, filepath: str, content_type: str) -> None:
        try:
            with open(filepath, "rb") as file:
                payload = file.read()
            self._send_response(conn, "200 OK", content_type, payload)
        except OSError:
            self._send_response(conn, "404 Not Found")

    def runner(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("", 80))
        s.listen(5)

        while True:
            conn, addr = s.accept()
            try:
                conn.settimeout(SOCKET_TIMEOUT_S)
                request, body = WebServer.receive_full_request(conn)
                method, path = WebServer._parse_request_line(request)

                if method == "GET" and path == "/data":
                    payload = json.dumps(self.__read_json()).encode("utf-8")
                    self._send_response(conn, "200 OK", "application/json", payload)
                elif method == "GET" and path == "/style.css":
                    self._serve_static(conn, "./web_connectivity/style.css", "text/css")
                elif method == "GET" and path == "/index.js":
                    self._serve_static(conn, "./web_connectivity/index.js", "application/javascript")
                elif method == "GET" and path == "/favicon.ico":
                    self._send_response(conn, "204 No Content")
                elif method == "GET" and path in ("/", "/webpage.html"):
                    response_bytes = self.__web_page().encode("utf-8")
                    self._send_response(conn, "200 OK", "text/html", response_bytes)
                elif method == "POST" and path == "/update":
                    new_data = json.loads(body)
                    if not isinstance(new_data, dict):
                        raise ValueError("Expected JSON object")
                    self.__replace_json(new_data)
                    self._send_response(conn, "200 OK", body=b"UPDATED")
                elif method == "POST" and path == "/lock":
                    if _edit_lock.acquire(False):
                        self._send_response(conn, "200 OK", body=b"LOCKED")
                    else:
                        self._send_response(conn, "423 Locked", body=b"ALREADY LOCK")
                elif method == "POST" and path == "/unlock":
                    try:
                        _edit_lock.release()
                    except RuntimeError:
                        pass
                    self._send_response(conn, "200 OK", body=b"UNLOCKED")
                elif method == "POST" and path in ("/timeformat", "/time_format"):
                    payload = json.loads(body)
                    if payload.get("use24Hour") is None:
                        self._send_response(conn, "400 Bad Request", body=b"INVALID FORMAT")
                    else:
                        self.__update_fields({"use24Hour": payload["use24Hour"]})
                        self._send_response(conn, "200 OK", body=b"FORMAT UPDATED")
                elif method == "POST" and path == "/mute":
                    payload = json.loads(body)
                    if payload.get("mute") is None:
                        self._send_response(conn, "400 Bad Request", body=b"INVALID MUTE STATUS")
                    else:
                        self.__update_fields({"mute": payload["mute"]})
                        self._send_response(conn, "200 OK", body=b"MUTE UPDATED")
                elif method == "POST" and path == "/volume":
                    payload = json.loads(body)
                    if payload.get("volume") is None:
                        self._send_response(conn, "400 Bad Request", body=b"INVALID VOLUME")
                    else:
                        self.__update_fields({"volume": payload["volume"]})
                        self._send_response(conn, "200 OK", body=b"VOLUME UPDATED")
                elif method == "POST" and path == "/set_local_time":
                    payload = json.loads(body)
                    if payload.get("localTime") is None:
                        self._send_response(conn, "400 Bad Request", body=b"INVALID TIME")
                    else:
                        self.__update_fields({"Time": payload["localTime"]})
                        self._send_response(conn, "200 OK", body=b"LOCAL TIME UPDATED")
                elif method == "POST" and path == "/choice":
                    payload = json.loads(body)
                    choice = payload.get("choice", payload.get("nowplaying"))
                    if choice is None:
                        self._send_response(conn, "400 Bad Request", body=b"INVALID CHOICE")
                    else:
                        self.__update_fields({"nowplaying": choice})
                        self._send_response(conn, "200 OK", body=b"CHOICE UPDATED")
                else:
                    self._send_response(conn, "404 Not Found")
            except ValueError as e:
                print(f"Bad request from {addr}: {e}")
                try:
                    self._send_response(conn, "400 Bad Request", body=b"BAD REQUEST")
                except Exception:
                    pass
            except Exception as e:
                print(f"Error handling request from {addr}: {e}")
            finally:
                conn.close()
