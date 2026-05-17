from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
from threading import Lock
from typing import Dict, List

from app.core.config import Settings, resolve_path
from app.domain.models import ConversationTurn


class SessionService:
    def __init__(self, settings: Settings, max_turns: int = 10) -> None:
        self.settings = settings
        self.max_turns = max_turns
        self._sessions: Dict[str, List[ConversationTurn]] = defaultdict(list)
        self._lock = Lock()
        self._store_path = resolve_path(settings.session_store_path)
        self._store_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def append_turn(self, session_id: str, role: str, message: str) -> None:
        with self._lock:
            turns = self._sessions[session_id]
            turns.append(
                ConversationTurn(
                    role=role,
                    message=message,
                    created_at=datetime.now(timezone.utc),
                )
            )
            self._sessions[session_id] = turns[-self.max_turns :]
            self._persist()

    def get_history(self, session_id: str) -> List[ConversationTurn]:
        with self._lock:
            return list(self._sessions.get(session_id, []))

    def _load(self) -> None:
        if not self._store_path.exists():
            return
        data = json.loads(self._store_path.read_text(encoding="utf-8"))
        for session_id, turns in data.items():
            self._sessions[session_id] = [
                ConversationTurn(
                    role=turn["role"],
                    message=turn["message"],
                    created_at=datetime.fromisoformat(turn["created_at"]),
                )
                for turn in turns
            ]

    def _persist(self) -> None:
        payload = {
            session_id: [
                {
                    "role": turn.role,
                    "message": turn.message,
                    "created_at": turn.created_at.isoformat(),
                }
                for turn in turns
            ]
            for session_id, turns in self._sessions.items()
        }
        self._store_path.write_text(json.dumps(payload, ensure_ascii=True, indent=2), encoding="utf-8")
