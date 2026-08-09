# ASR Transcription and Manual Proofreading Guide

This project preserves two independent, untouched ASR outputs. It does not add a punctuation model, call an LLM, or generate a claimed final transcript automatically.

## 1. Prepare the source

Keep the source recording and all generated artifacts in a private working directory. Use a local installation of FFmpeg and Python 3.10 or newer. Keep both model checkpoints outside the repository and pass their paths explicitly.

## 2. Segment without cutting sentences

Run `dual-asr-segment` on the recording. The segmenter extracts 16 kHz mono PCM and chooses a detected silence between 15 and 58 seconds whenever possible. When a continuous speech span exceeds the model input limit, it uses a three-second overlap. Inspect the manifest and retain segment order; do not manually trim a segment in the middle of a sentence.

## 3. Run both models independently

Run Fun-ASR-Nano and FireRedASR2-AED as separate sequential jobs. Start with batch size `1` for high accuracy and lower peak VRAM. If GPU memory is constrained, use the model's supported CPU/offload configuration and reduce batch size before considering shorter segments. Never run both model processes concurrently on a constrained GPU.

Both runners write checkpointed JSONL. A rerun resumes missing segment IDs. `itn=False` is used where supported; no punctuation restoration or LLM rewriting is performed.

Treat model snapshots as executable dependencies. Do not use `--trust-remote-code` unless the local FunASR snapshot has been reviewed and comes from a trusted source.

## 4. Render raw outputs

Use `dual-asr-render-raw` once for each JSONL file. The renderer only removes an exact text overlap created by a fallback boundary and otherwise preserves model output. These files are evidence, not a final transcript.

## 5. Build a paired review workspace

Use `dual-asr-review-workspace` to align the two raw outputs by segment ID. Review every row against the audio and compare both models before making an editorial decision.

## 6. Human final transcription standard

The final document is written manually:

- Rejoin lines split by a segment boundary; keep a sentence intact even when the boundary falls inside it.
- Use normal Chinese punctuation and paragraph breaks based on meaning, speaker change, and topic transition.
- Prefer the audio when the models disagree. Use the second model to resolve names, dates, places, quotations, and technical terms.
- Establish one spelling for every person's name and use it consistently throughout.
- Preserve every substantive statement. Remove only unmistakable ASR duplication, false starts, and empty filler such as repeated confirmation questions when the recording shows they carry no content.
- For interviews, label speakers only when the audio establishes the speaker. For a lecture delivered by one person, omit a repeated speaker label; add a label again when a host or another speaker resumes.
- Do not silently invent words, summarize, modernize historical claims, or replace uncertain audio with a plausible guess. Mark a genuinely unresolved word for a later audio check.

The release process should retain the raw files privately so that every final editorial choice remains auditable.
