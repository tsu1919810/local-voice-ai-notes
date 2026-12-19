"""Generic recognition thread separation skeleton.

Capture, recognition, reply waiting, TTS generation, and playback are
separated with queues so one stage does not block the others for long.
Replace the placeholder functions with local implementations.
"""

from __future__ import annotations

import queue
import threading
from typing import Callable


def recognition_worker(
    audio_blocks: queue.Queue[bytes | None],
    transcripts: queue.Queue[str | None],
    recognize: Callable[[bytes], str],
) -> None:
    while True:
        block = audio_blocks.get()
        if block is None:
            transcripts.put(None)
            return
        text = recognize(block)
        if text:
            transcripts.put(text)


def reply_worker(
    transcripts: queue.Queue[str | None],
    replies: queue.Queue[str | None],
    decide_reply: Callable[[str], str],
    play_acknowledgement: Callable[[], None],
) -> None:
    while True:
        text = transcripts.get()
        if text is None:
            replies.put(None)
            return
        # React immediately, then decide the contextual reply.
        play_acknowledgement()
        replies.put(decide_reply(text))


def playback_worker(
    replies: queue.Queue[str | None],
    synthesize_and_play: Callable[[str], None],
) -> None:
    while True:
        reply = replies.get()
        if reply is None:
            return
        synthesize_and_play(reply)


if __name__ == "__main__":
    audio_blocks: queue.Queue[bytes | None] = queue.Queue()
    transcripts: queue.Queue[str | None] = queue.Queue()
    replies: queue.Queue[str | None] = queue.Queue()

    threads = [
        threading.Thread(
            target=recognition_worker,
            args=(audio_blocks, transcripts, lambda block: block.decode("utf-8")),
            daemon=True,
        ),
        threading.Thread(
            target=reply_worker,
            args=(
                transcripts,
                replies,
                lambda text: f"reply to: {text}",
                lambda: print("acknowledgement"),
            ),
            daemon=True,
        ),
        threading.Thread(
            target=playback_worker,
            args=(replies, lambda reply: print(reply)),
            daemon=True,
        ),
    ]
    for thread in threads:
        thread.start()

    audio_blocks.put("hello".encode("utf-8"))
    audio_blocks.put(None)
    for thread in threads:
        thread.join()
