"""The link between an editor and Meshroom, without the other side."""
from mrUiLibrary import Session


class FakeChannel:
    """Keeps the messages in `sent`, instead of sending them."""

    isOpen = True

    def __init__(self):
        self.sent = []

    def send(self, kind, data=b"", **values):
        self.sent.append((kind, values, data))


def openSession(data="", **values):
    """Return the session of an editor that has received this node. Its messages are in `sent`."""
    session = Session()
    session._channel = FakeChannel()
    session.sent = session._channel.sent
    receive(session, "node", data.encode(),
            **{"label": "Node", "inputs": {}, "dataNames": [], **values})
    return session


def receive(side, kind, data=b"", **values):
    """Give a message to a session or to an editor of Meshroom."""
    side._receive(kind, values, data)
