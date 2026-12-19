# Architecture

## Roles

### Local PC

- Microphone input
- Speech start/end detection
- STT
- Acknowledgement cache playback
- TTS generation and playback queue

### Chat AI

- Conversation context
- Reply text decisions
- Judgment and task execution when needed

Keeping voice I/O local allows fine control over model residency, caching, and playback timing. Keeping reasoning in the same chat AI avoids creating a separate voice-only persona or context.

## Two-stage response

### Stage 1: acknowledgement first

When speech end is detected, play a short pre-generated acknowledgement immediately.

Do not generate this acknowledgement with TTS at that moment. Cache short audio in advance so the system can react before the reply text is decided.

Acknowledgements should stay short. If they are too long, too repetitive, or mismatched to context, the conversation feels unnatural.

### Stage 2: contextual reply

In parallel with acknowledgement playback, send the STT result to the chat AI and wait for reply text.

After the reply is decided, generate TTS audio and play it. In the measured session, this took a median of about 5.3 seconds from speech end.

## Sentence splitting and lookahead generation

Sending the full reply to TTS at once delays playback until the whole reply is generated.

Instead, split the reply into short sentences:

```text
Full reply
  -> sentence 1
  -> sentence 2
  -> sentence 3

Generate sentence 1 -> start playing sentence 1
                         generate sentence 2 meanwhile
                         play sentence 2 after sentence 1
                         generate sentence 3 meanwhile
```

Separate generation and playback queues. Generate the next sentence while the current sentence plays.

Possible side effects:

- Unnatural intonation at sentence boundaries
- Choppy speech if sentences are too short
- Reading errors for numbers, proper nouns, and abbreviations without enough context
- Synchronization needs between playback order and subtitles or speech bubbles

Choose split points carefully and keep a fallback path that generates the full reply at once for comparison and rollback.

## Recognition thread separation

Voice input involves recording, voice activity detection, STT, waiting for replies, and TTS playback at the same time.

Separate at least these workers:

- Audio capture
- Voice activity detection and STT
- Sending to AI and waiting for replies
- TTS generation
- Audio playback

Pass work through queues so no worker blocks the others for a long time. In particular, do not stop microphone input while waiting for an AI reply, and do not stop playback while generating TTS.

Barge-in handling is a separate design question. Whether to stop playback when the user starts speaking depends on false detection rates and conversational naturalness.

## Conversation patterns

Mechanical latency reduction has limits because reply text still needs to be decided each time.

The next direction is to grow conversation patterns by scene so reply candidates can be narrowed faster. Organize scene, previous utterance type, desired reply length, and responses to avoid. Record which responses felt natural and which did not, then update candidate priorities.

This is not fixing conversation to canned lines. It is groundwork for producing the first short reaction quickly, then generating the continuation from context.
