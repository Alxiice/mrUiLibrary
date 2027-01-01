"""Files of an editor, such as painted images, kept inside the node.

They are in hidden attributes of the node, so they are always with it: in the project file, in a
copy, and in an imported project. The work of the editor is a text in another attribute, and only
has the names of the files. Meshroom computes the node again when this text changes.

The name of a file starts with its attribute, such as `masks/3fa9c1.png`.
"""
import json
import sys
from base64 import b64decode
from collections.abc import Iterable
from functools import lru_cache


def makeDataEmbedding(name: str):
    """Return an attribute that keeps files in a node: a JSON text, with the files by name.

    It is not enabled, so Meshroom does not show it. Its text field would cut the text, and lose
    the files. It is a normal StringParam, because Meshroom cannot open a project that has an
    attribute of an unknown class, when the plugin is not installed.
    """
    # Imported here, because the launcher also uses this file, and its tests run without Meshroom.
    from meshroom.core import desc  # pyright: ignore[reportMissingImports]
    return desc.StringParam(name=name, label=name, description="Files of the editor.", value="",
                            enabled=False, invalidate=False)


def readFiles(node, attributeNames: Iterable[str]) -> dict[str, str]:
    """Return the files of these attributes, by name. Their content is in base64."""
    return {f"{attributeName}/{fileName}": content
            for attributeName in attributeNames
            for fileName, content in _parseFiles(node.attribute(attributeName).value).items()}


@lru_cache(maxsize=1)  # A node reads its files one by one, and parsing a large text is slow.
def _parseFiles(text: str) -> dict[str, str]:
    """Return the files of an attribute, from its text.

    Python keeps a single copy of the texts given to sys.intern. So the undo steps of Meshroom
    share the files that did not change, and a save only takes the memory of its new files.
    """
    return {fileName: sys.intern(content)
            for fileName, content in json.loads(text or "{}").items()}


def writeFiles(node, attributeNames: Iterable[str], files: dict[str, str]) -> None:
    """Replace the files of these attributes."""
    for attributeName in attributeNames:
        start = f"{attributeName}/"
        content = {name.removeprefix(start): text for name, text in files.items()
                   if name.startswith(start)}
        node.attribute(attributeName).value = json.dumps(content) if content else ""


def readData(node, name: str) -> bytes:
    """Return the content of a file, from the name that `Session.writeData` gave."""
    files = readFiles(node, [name.split("/")[0]])
    if name not in files:
        raise FileNotFoundError(f"The node '{node.name}' does not have the file '{name}'.")
    return b64decode(files[name])
