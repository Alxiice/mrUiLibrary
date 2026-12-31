"""Node that opens the demos of mrUiLibrary."""
from pathlib import Path

# The nodes import the library from their own package, as `.nodeLink`. So each plugin has its own
# copy in Meshroom. In a real plugin, the library is in Path(__file__).parents[2] / "mrUiLibrary".
__path__.append(str(Path(__file__).parents[3]))
