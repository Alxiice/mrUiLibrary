"""Window of the demo. It runs in its own process, outside of Meshroom."""
import sys
from pathlib import Path

# A real plugin has the library in its venv, and does not need this line.
sys.path.insert(0, str(Path(__file__).parents[3]))
