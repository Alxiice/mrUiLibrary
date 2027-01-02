"""The code in the pages of the documentation."""
import re
from pathlib import Path
from textwrap import dedent

START = Path(__file__).parents[1] / "docs" / "start"


def writeCode(page: str, folder: Path) -> None:
    """Write the files that a page of "Get started" shows in a folder."""
    blocks = re.findall(r'^( *)```\w+ title="(.+?)"\n(.*?)^\1```$',
                        (START / page).read_text("utf-8"), re.MULTILINE | re.DOTALL)
    for _, name, code in blocks:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dedent(code), "utf-8")
