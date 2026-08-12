# Dual ASR Workflow

[English](README.md) | [中文](README.zh-CN.md)

## Project Overview

`dual-asr-workflow` is a portable command-line workflow for long-form transcription with two independently run local ASR engines. The current adapters and validation target Chinese speech through Fun-ASR-Nano and FireRedASR2-AED-L. It prepares silence-aware audio segments, runs each engine independently, keeps raw recognition text untouched, and creates a paired workspace for human proofreading.

The repository contains orchestration code only. It does not ship model checkpoints, download weights, include media, or publish recognition results.

## Features

- 16 kHz mono extraction through FFmpeg.
- Silence-aware 15-58 second segmentation that avoids cutting sentences when possible.
- Three-second fallback overlap for continuous speech longer than the model input limit.
- Checkpointed, sequential FunASR and FireRedASR2 adapters.
- Conservative batch defaults for shared GPU/CPU memory.
- Raw JSONL and TXT rendering without punctuation restoration or LLM post-processing.
- Paired, segment-aligned review records for manual final transcription.
- Bilingual guidance for names, speakers, paragraphs, repetitions, and unresolved audio.

## Screenshots

This is a CLI project; there is no GUI to capture.

## Installation

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Install FFmpeg separately and make `ffmpeg` and `ffprobe` available on `PATH`. Install the FunASR and FireRedASR2 runtimes and checkpoints according to their upstream licenses and instructions. This repository never downloads them automatically.

## Usage

Keep all paths below in a private workspace outside this repository:

```bash
dual-asr-segment --video /private/input/course.mp4 --audio /private/run/audio.wav --segments-dir /private/run/segments --manifest /private/run/manifest.jsonl
dual-asr-run-funasr --model-dir /private/models/Fun-ASR-Nano --manifest /private/run/manifest.jsonl --output-jsonl /private/run/funasr.jsonl --batch-size 1
dual-asr-run-firered --model-dir /private/models/FireRedASR2-AED-L --manifest /private/run/manifest.jsonl --output-jsonl /private/run/firered.jsonl --batch-size 1
dual-asr-render-raw --input-jsonl /private/run/funasr.jsonl --output-txt /private/run/funasr_raw.txt
dual-asr-render-raw --input-jsonl /private/run/firered.jsonl --output-txt /private/run/firered_raw.txt
dual-asr-review-workspace --funasr-jsonl /private/run/funasr.jsonl --firered-jsonl /private/run/firered.jsonl --output-jsonl /private/run/review.jsonl
```

Run the models sequentially. Start at batch size `1` and use the CPU/offload options documented by the model packages when VRAM is constrained. Pass `--trust-remote-code` only for a reviewed, trusted local FunASR snapshot that requires it. Read [the ASR transcription guide](docs/ASR_TRANSCRIPTION_GUIDE.md) before writing a final transcript.

## Build Instructions

```bash
python -m pip install -e ".[dev]"
python -m build
pytest
ruff check .
```

## Project Structure

```text
src/                   segmentation, raw render, review pairing, model adapters
docs/                  English and Chinese manual workflow guides
tests/                 dependency-free unit tests
.github/               CI, CodeQL, and Dependabot configuration
```

## Roadmap

- Add optional manifest validation and audio-duration diagnostics.
- Add more local ASR adapter modules without changing raw-output semantics.
- Add reproducible sample fixtures that contain no personal recordings.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Keep recordings, checkpoints, transcripts, credentials, and machine-specific paths outside commits.

## License

The orchestration code is licensed under the [Apache License 2.0](LICENSE). Upstream ASR projects, model weights, and FFmpeg have their own licenses.

## FAQ

**Is the workflow limited to Chinese speech?** The current adapters and validation cover Chinese speech. The orchestration is language-agnostic, and additional local ASR adapters can be added without changing its raw-output workflow.

**Does this produce a polished final transcript?** No. It produces raw evidence and a paired review workspace; the final document is manually proofread.

**Does it add punctuation or call an LLM?** No.

**Can I run both models at once?** Sequential execution is the default recommendation when GPU memory is shared.

**What if a segment boundary falls inside a sentence?** Use the overlap-aware raw renderer, then manually rejoin the sentence while proofreading. Do not discard content at a boundary.

## Acknowledgements

This workflow integrates local interfaces from FunASR/Fun-ASR-Nano and FireRedASR2. Please follow their upstream documentation and licenses.

## Disclaimer

This software is provided on an **AS IS** and **AS AVAILABLE** basis, without warranties of any kind. To the maximum extent permitted by law, the authors and contributors are not liable for any direct, indirect, incidental, special, consequential, or other loss arising from use or inability to use this software. You assume all risks, including recognition errors, data loss, hardware cost, and compliance obligations. Use the project only with recordings and model assets you are entitled to process, and do not use it for unlawful surveillance, impersonation, harassment, or other unlawful activity.
