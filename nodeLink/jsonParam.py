"""Attribute that keeps the work done in an editor."""
import json

from meshroom.core import desc  # pyright: ignore[reportMissingImports]


class JsonParam(desc.StringParam):
    """JSON text that only an editor writes. A change of the text invalidates the node.

    Meshroom's text field keeps 32767 characters, and writes the cut text back when it loses the
    focus. Refusing invalid JSON keeps the work.
    """

    def validateValue(self, value: str) -> str:
        """Return the text, or raise a ValueError if it is not valid JSON."""
        value = super().validateValue(value)
        if value:
            json.loads(value)
        return value
