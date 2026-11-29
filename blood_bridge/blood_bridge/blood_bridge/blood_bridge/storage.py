import json
from pathlib import Path
from typing import Dict, Any


class DispatchLogger:
    def __init__(self, log_path: str = "dispatch_audit_log.json"):
        self.path = Path(log_path)

    def record_dispatch(self, entry: Dict[str, Any]) -> None:
        history = []
        if self.path.exists():
            try:
                history = json.loads(self.path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                history = []
        history.append(entry)
        self.path.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
      
