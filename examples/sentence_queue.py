"""Generic sentence splitting and lookahead generation skeleton.

Split a reply into short sentences, generate audio in a worker, and play
sentences in order while later sentences are generated.
"""

from __future__ import annotations

import queue
import re
import threading
from typing import Callable, Iterable


def split_sentences(text: str) -> list[str]:
    """Split text at sentence-ending punctuation, keeping punctuation."""
    parts = re.findall(r"[^.!?。！？]+[.!?。！？]?", text.strip())
    return [part.strip() for part in parts if part.strip()]


def run_sentence_pipeline(
    sentences: Iterable[str],
    generate_audio: Callable[[str], bytes],
    play_audio: Callable[[bytes], None],
) -> None:
    """Generate in one thread and play in order in the caller thread."""
    audio_queue: queue.Queue[bytes | None] = queue.Queue(maxsize=2)

    def producer() -> None:
        for sentence in sentences:
            audio_queue.put(generate_audio(sentence))
        audio_queue.put(None)

    thread = threading.Thread(target=producer, daemon=True)
    thread.start()

    while True:
        audio = audio_queue.get()
        if audio is None:
            break
        play_audio(audio)

    thread.join()


if __name__ == "__main__":
    reply = "First sentence. Second sentence. Third sentence."
    run_sentence_pipeline(
        split_sentences(reply),
        generate_audio=lambda text: text.encode("utf-8"),
        play_audio=lambda audio: print(audio.decode("utf-8")),
    )
