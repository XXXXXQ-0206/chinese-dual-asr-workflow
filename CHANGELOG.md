# Changelog

All notable changes to this project are documented here.

## Unreleased

- Renamed the public project and repository branding to `dual-asr-workflow`.
- Generalized the project description while retaining the current Chinese model validation.
- Kept the existing `chinese_dual_asr` Python namespace for compatibility.

## [1.0.1] - 2026-08-09

- Upgraded GitHub Actions and CodeQL actions to their Node 24-compatible releases.

## [1.0.0] - 2026-08-09

- Initial public release of the portable dual-ASR orchestration workflow.
- Added silence-aware 16 kHz mono segmentation with short fallback overlap.
- Added independent raw Fun-ASR-Nano and FireRedASR2-AED adapters.
- Added overlap-aware raw text rendering and paired human-review manifests.
- Added bilingual documentation, CI, CodeQL, Dependabot, and community health files.
