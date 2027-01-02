"""Check of the package that the plugins install."""
import os
import subprocess
import sys
import zipfile
from pathlib import Path

from pageCode import writeCode

LIBRARY = Path(__file__).parents[1]
PACKAGES = "venv/Lib/site-packages" if sys.platform == "win32" else (
    "venv/lib/python3.11/site-packages")

USE_LIBRARY = """
from pathlib import Path

import mrUiLibrary
from myPlugin.nodeLink import channel
from PySide6.QtGui import QGuiApplication

app = QGuiApplication([])
Path("Main.qml").write_text("import MrUiLibrary; EditorWindow { BarButton { text: 'A' } }")
engine = mrUiLibrary.openWindow("Main.qml")
print(mrUiLibrary.__file__)
print(channel.__file__)
"""


def testPluginFindsItsInstalledLibrary(tmp_path):
    subprocess.run([sys.executable, "-m", "hatchling", "build", "-t", "wheel", "-d", tmp_path],
                   cwd=LIBRARY, check=True, capture_output=True)
    packages = tmp_path / PACKAGES
    with zipfile.ZipFile(next(tmp_path.glob("*.whl"))) as wheel:
        wheel.extractall(packages)
    writeCode("installation.md", tmp_path)
    paths = os.pathsep.join([str(packages), str(tmp_path / "meshroom")])
    result = subprocess.run([sys.executable, "-c", USE_LIBRARY], cwd=tmp_path, text=True,
                            capture_output=True, env={**os.environ, "PYTHONPATH": paths})
    assert result.returncode == 0, result.stderr
    installed = packages / "mrUiLibrary"
    assert [Path(line) for line in result.stdout.splitlines()] == [
        installed / "__init__.py", installed / "nodeLink" / "channel.py"]
