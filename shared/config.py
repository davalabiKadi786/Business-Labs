"""Small .env loader; existing process environment always takes precedence."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]

def load_dotenv():
    path = ROOT / '.env'
    if not path.exists():
        return
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        name, value = line.split('=', 1)
        name, value = name.strip(), value.strip()
        if value[:1] == value[-1:] and value.startswith(('"', "'")):
            value = value[1:-1]
        os.environ.setdefault(name, value)

load_dotenv()
