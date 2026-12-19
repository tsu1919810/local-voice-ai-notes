# AMD Notes

Local AI voice information often assumes CUDA. With an AMD GPU, the first blocker is often not whether a model exists, but which execution path can run it.

These notes summarize the AMD path used to reach real sessions with an AMD Radeon RX 6700 XT 12GB.

## Conclusion

AMD does not make this impossible.

The important points are:

1. Decide first whether to use ROCm, Vulkan, or CPU paths.
2. Check whether residency and generation fit together in 12GB VRAM.
3. Measure latency by segment and separate GPU work from CPU-sufficient work.

In this setup, contextual replies took a median of about 5.3 seconds and TTS first sound was about 0.13-0.36 seconds. The bottleneck was reply-text decision time, not TTS generation itself.

## ROCm path

For PyTorch-based models on Linux, confirm the ROCm build and GPU architecture support first.

On the RX 6700 XT, this environment variable was required in some environments:

```bash
HSA_OVERRIDE_GFX_VERSION=10.3.0
```

Without it, startup could crash immediately. When reproducing on AMD, check this before suspecting model code.

Suggested check order:

1. GPU visible to OS and driver
2. ROCm build in use
3. Whether `HSA_OVERRIDE_GFX_VERSION=10.3.0` is needed
4. Small operation actually uses the GPU
5. VRAM is sufficient with the model resident

Start small to isolate failures.

## Vulkan path

If a GGUF model or inference runtime supports Vulkan, AMD GPUs may be usable without CUDA.

Running on Vulkan does not guarantee practical Japanese quality or speed. Measure:

- First-sound latency for short sentences
- Generation time for short sentences
- Japanese reading clarity
- Resident VRAM use
- Stability under repeated generation

Stronger quantization reduces size but can make Japanese harder to understand. Decide by listening comparison and speed measurement together.

## CPU residency split

Not everything needs to be on the GPU.

CPU-sufficient work can include:

- Microphone input and voice activity detection
- Acknowledgement cache playback
- Playback and generation queue management
- Light STT or partial recognition
- Latency logging and aggregation

Putting only heavy TTS generation on the GPU makes a resident setup easier within 12GB VRAM.

If both STT and TTS use large resident GPU models, weights may fit while working memory and concurrent execution do not.

## Reading 12GB VRAM

Do not judge by weight size alone. Check:

- Model weights
- Resident working memory
- KV cache
- Concurrent execution
- Warm-up peak
- Other GPU processes

Measure in a shape close to real sessions.

## Safety notes

- Do not expose local APIs to external networks without authentication.
- Decide storage scope for recordings, STT results, replies, and generated audio.
- Do not commit recordings, history, config files, or credentials to public repositories.
- Check licenses for models, voices, and generated output separately.
- Be explicit about what is sent to external AI services.
