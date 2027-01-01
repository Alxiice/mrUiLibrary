"""Messages between Meshroom and an editor, on a local socket.

A local socket is a link between two programs of the same computer. Nothing else writes in it, not
even `print`. Both sides use this file, and session.py lists the messages.

A message is a line of JSON, then its data, which are bytes:

    {"kind": "file", "size": 1024, "name": "masks/3fa9c1.png"}
    <1024 bytes>

The size says where the data ends, so the data can contain anything.
"""
import json
from typing import Any

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QLocalSocket


class Channel(QObject):
    """Sends messages to the other side of a socket, and receives its own."""

    received = Signal(str, object, object)  # Kind, values by name, and data of a message.
    closed = Signal()  # The other side has stopped.

    def __init__(self, socket: QLocalSocket) -> None:
        super().__init__()
        socket.setParent(self)
        self._socket: QLocalSocket = socket
        self._header: dict[str, Any] = {}  # Of the message whose data has not arrived yet.
        socket.readyRead.connect(self._read)
        socket.disconnected.connect(self.closed)

    @property
    def isOpen(self) -> bool:
        return self._socket.state() == QLocalSocket.LocalSocketState.ConnectedState

    def send(self, kind: str, data: bytes = b"", **values: Any) -> None:
        """Send a message. The values must be small: what is large goes in the data."""
        header = {"kind": kind, "size": len(data), **values}
        self._socket.write(json.dumps(header).encode() + b"\n" + data)

    def _read(self) -> None:
        """Give the messages that have arrived. A large one arrives in several parts."""
        while self._header or self._socket.canReadLine():
            if not self._header:
                self._header = json.loads(bytes(self._socket.readLine().data()))
            if self._socket.bytesAvailable() < self._header["size"]:
                return  # Qt calls this again when more arrives.
            values, self._header = self._header, {}
            data = bytes(self._socket.read(values.pop("size")).data())
            self.received.emit(values.pop("kind"), values, data)
