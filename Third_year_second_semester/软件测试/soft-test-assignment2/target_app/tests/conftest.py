import sys
from pathlib import Path

# 使 `import login_system` 解析到与本 tests 目录并列的 target_app/login_system
_APP_ROOT = Path(__file__).resolve().parents[1]
if str(_APP_ROOT) not in sys.path:
    sys.path.insert(0, str(_APP_ROOT))
