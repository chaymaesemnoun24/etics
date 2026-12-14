import sys
from pathlib import Path

# permet "from decoupage import ..." depuis les tests
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
