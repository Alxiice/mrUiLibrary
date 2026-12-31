"""Check of the QML files."""
import subprocess
import sys
from pathlib import Path

LIBRARY = Path(__file__).parents[1]
QML_FOLDER = LIBRARY / "qml"


def testQmlFilesHaveNoWarnings():
    files = [*QML_FOLDER.rglob("*.qml"), *(LIBRARY / "example" / "demo").glob("*.qml")]
    linter = Path(sys.executable).with_name("pyside6-qmllint")
    result = subprocess.run([linter, "--max-warnings", "0", "-I", QML_FOLDER, *files],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
