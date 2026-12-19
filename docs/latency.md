# Latency Measurement

## Why segment measurement matters

Total time alone does not show what to fix. Segment measurement separates model replacement needs from reply-decision delay and queue design problems.

Measure:

- Speech end to acknowledgement playback
- Speech end to STT finalization
- STT finalization to reply decision
- Reply decision to TTS first sound
- Speech end to contextual reply first sound

## Observed pattern

In the measured session:

- Contextual reply: median about 5.3 seconds
- TTS first sound: about 0.13-0.36 seconds

Even when TTS first sound is fast, users feel the seconds spent waiting for reply text as latency.

Acknowledgement-first playback prevents that wait from feeling like no reaction. It does not by itself make the contextual reply faster, so measure both.

## Effective directions

1. Play a pre-generated acknowledgement immediately after speech end.
2. Decide the contextual reply in parallel.
3. Split replies into short sentences and generate/play in order.
4. Grow conversation patterns by scene so candidates can be narrowed faster.
5. Separate recognition, reasoning, generation, and playback workers with queues.

## Model selection notes

When choosing models, check more than speed:

- Japanese recognition and reading quality
- First-sound latency for short sentences
- Resident memory use
- Supported OS and GPU paths
- Model and voice licenses
- Commercial use and redistribution terms
- External transmission behavior

Before replacing a GPU or model, measure the latency breakdown. If reply decision takes seconds, shaving hundreds of milliseconds from TTS generation will not change perceived latency much.
