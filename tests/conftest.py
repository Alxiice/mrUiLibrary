"""Settings of the tests."""
import os
import sys
from pathlib import Path

# Python finds the library by the name of its folder, like in a plugin.
sys.path.insert(0, str(Path(__file__).parents[2]))
sys.path.insert(0, str(Path(__file__).parents[1] / "example"))

# The code of an installed Meshroom. Without it, the tests of the node are skipped.
if "MESHROOM_INSTALL_DIR" in os.environ:
    # Last, because it also has incomplete copies of standard modules.
    sys.path.append(str(Path(os.environ["MESHROOM_INSTALL_DIR"], "lib")))

from mrUiLibrary.testing import app, openQml, qmlWarnings  # noqa: E402, F401
