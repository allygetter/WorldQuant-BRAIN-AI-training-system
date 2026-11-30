import os
import sys
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ["COPILOT_DATA_DIR"] = _tmp + "/data"
os.environ["COPILOT_KB_DIR"] = _tmp + "/kb"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
