"""Generic acknowledgement cache skeleton.

Pre-generate short acknowledgement audio files and play one immediately
after speech ends, while the contextual reply is being decided.
No environment-specific values are included.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class AcknowledgementCache:
    """Choose cached acknowledgement audio without repeating too often."""

    audio_files: list[Path]
    play_audio: Callable[[Path], None]
    recent: list[Path] = field(default_factory=list)
    recent_limit: int = 3

    def choose(self) -> Path:
        if not self.audio_files:
            raise ValueError("audio_files must not be empty")
        candidates = [p for p in self.audio_files if p not in self.recent]
        if not candidates:
            candidates = self.audio_files
        chosen = random.choice(candidates)
        self.recent.append(chosen)
        self.recent = self.recent[-self.recent_limit :]
        return chosen

    def play_now(self) -> Path:
        chosen = self.choose()
        self.play_audio(chosen)
        return chosen


if __name__ == "__main__":
    cache = AcknowledgementCache(
        audio_files=[Path("ack_01.wav"), Path("ack_02.wav")],
        play_audio=lambda path: print(f"play {path}"),
    )
    cache.play_now()
