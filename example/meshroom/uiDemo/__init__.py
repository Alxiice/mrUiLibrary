"""Node that opens the demos of mrUiLibrary."""
from pathlib import Path

# The nodes import the library from their own package, as `.nodeLink`. So each plugin has its own
# copy in Meshroom. A real plugin finds it in its venv: see docs/start/installation.md.
__path__.append(str(Path(__file__).parents[3]))
