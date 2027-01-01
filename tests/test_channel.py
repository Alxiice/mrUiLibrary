"""Tests of the messages between two programs, with a real local socket."""
import pytest
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtTest import QTest

from mrUiLibrary.nodeLink.channel import Channel
from test_backgroundTask import waitUntil


@pytest.fixture
def sockets(app):
    """Both ends of a local socket."""
    server = QLocalServer()
    assert server.listen("mrUiLibraryTest")
    socket = QLocalSocket()
    socket.connectToServer(server.serverName())
    assert server.waitForNewConnection(5000)
    yield socket, server.nextPendingConnection()
    server.close()


def collect(channel):
    """Return the list where the messages of a channel arrive."""
    messages = []
    channel.received.connect(lambda *message: messages.append(message))
    return messages


def testDataCanContainAnything(sockets):
    sender, receiver = (Channel(socket) for socket in sockets)
    messages = collect(receiver)
    image = bytes(range(256)) * 10000  # With ends of lines, and too large to arrive at once.
    sender.send("file", image, name="masks/é.png")
    sender.send("file", b'{"kind": "save"}\n', name="text")
    sender.send("save", reload=False)
    waitUntil(lambda: len(messages) == 3)
    assert messages == [("file", {"name": "masks/é.png"}, image),
                        ("file", {"name": "text"}, b'{"kind": "save"}\n'),
                        ("save", {"reload": False}, b"")]


def testMessageThatArrivesInPartsIsGivenOnce(sockets):
    socket, receiver = sockets[0], Channel(sockets[1])
    messages = collect(receiver)
    for part in (b'{"kind": "sa', b've", "size": 4}', b"\nte", b"xt"):
        assert messages == []
        socket.write(part)
        QTest.qWait(20)
    waitUntil(lambda: messages)
    assert messages == [("save", {}, b"text")]


def testBothSidesKnowWhenTheOtherStops(sockets):
    first, second = (Channel(socket) for socket in sockets)
    closed = []
    second.closed.connect(lambda: closed.append(True))
    assert second.isOpen
    first._socket.abort()
    waitUntil(lambda: closed)
    assert not second.isOpen
