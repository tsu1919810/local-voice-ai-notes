# Local Voice Conversation Bridge

A local voice conversation setup that connects local speech recognition (STT) and speech synthesis (TTS) with the same AI used for text chat.

The goal is not to build a separate voice-only AI. The chat AI keeps the conversation context and decides replies, while the local PC handles listening and speaking.

This repository draft shares the architecture and latency-reduction ideas only. It does not include any specific voice, lines, recordings, or personal conversation content.

## Articles

- Main article: https://note.com/joyful_1919810/n/n844f9d157033
- AMD notes: https://note.com/joyful_1919810/n/ne3b05b38ea1e

## Key idea

Perceived latency was dominated not by TTS generation itself, but by the time spent waiting for the reply text to be decided.

The design therefore uses a two-stage response:

1. Play a short pre-generated acknowledgement immediately after the user finishes speaking.
2. While it plays, the chat AI decides a contextual reply.
3. Split the reply into short sentences and generate/play them in order.
4. Grow conversation patterns by scene so the first short reply can be chosen faster.

Sentence splitting and lookahead generation are improvement candidates derived from measurement. The two-stage response, acknowledgement-first playback, and recognition-thread separation were used in real sessions.

## Measured values

These are measurements from a specific environment and session. They are not guarantees for other environments.

| Item | Measured | Condition |
|---|---:|---|
| Time to contextual reply | median about 5.3 s | Real session on 2026-12-17, two-stage setup |
| TTS first sound | about 0.13-0.36 s | Local TTS kept resident |
| Short-sentence TTS | generally under 1 s | Existing short-sentence measurements |

The GPU used was an AMD Radeon RX 6700 XT 12GB. See [docs/amd.md](docs/amd.md) for AMD-specific notes.

## Architecture

See [docs/architecture.md](docs/architecture.md).

```text
Microphone
  |
  v
Local PC: voice activity detection
  |
  v
Local PC: STT
  |
  +--> acknowledgement cache --> play immediately
  |
  v
Chat AI: decide reply text
  |
  v
Split reply into short sentences
  |
  v
Local PC: TTS generation queue --> play sentences in order
```

## Reproduction outline

1. Prepare local STT
   - Detect speech start/end.
   - Keep the STT model resident; do not reload it per utterance.
   - Record recognition results and timing.

2. Prepare local TTS
   - Measure first-sound latency and generation time for short sentences.
   - Keep the model resident and treat the first generation as warm-up.
   - Check model and voice licenses.

3. Build an acknowledgement cache
   - Pre-generate short acknowledgements.
   - Avoid repeating the same one too often.
   - Play one immediately after speech ends, in parallel with reply generation.

4. Connect to the chat AI
   - Send STT results to the same AI used for text chat.
   - Measure time until reply text is decided.
   - Consider receiving the first short sentence earlier than the full reply.

5. Add sentence splitting and playback queues
   - Split replies into short sentences.
   - Separate generation and playback queues.
   - Generate the next sentence while the current one plays.

6. Measure latency by segment
   - Speech end to acknowledgement playback
   - Speech end to STT finalization
   - STT finalization to reply decision
   - Reply decision to TTS first sound
   - Speech end to contextual reply first sound

See [docs/latency.md](docs/latency.md).

## Examples

Generic skeletons only. They contain no environment-specific secrets.

- [examples/acknowledgement_cache.py](examples/acknowledgement_cache.py)
- [examples/sentence_queue.py](examples/sentence_queue.py)
- [examples/recognition_threads.py](examples/recognition_threads.py)

## Safety and privacy notes

- Do not expose local STT/TTS APIs to external networks without authentication.
- Bind local services to loopback by default.
- If another device must connect, keep it inside a VPN or private network, add authentication, and encrypt transport.
- Decide where recordings, STT results, replies, and generated audio are stored and how long they are kept.
- Do not commit recordings, history, config files, credentials, or model weights.
- Check licenses for code, model weights, voice data, and generated output separately.

## License

License is undecided. Do not assume permission to reuse, redistribute, or use commercially until a license is explicitly added.
