"""The plugin of the tutorial of the documentation, "Your first editor"."""
import re
from pathlib import Path

PAGE = Path(__file__).parents[1] / "docs" / "start" / "firstEditor.md"


def writeTutorial(folder: Path) -> None:
    """Write the files that the page shows in a folder."""
    blocks = re.findall(r'^```\w+ title="(.+?)"\n(.*?)^```$', PAGE.read_text("utf-8"),
                        re.MULTILINE | re.DOTALL)
    for name, code in blocks:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, "utf-8")
