# 双模型 ASR 转写工作流

[English](README.md) | [中文](README.zh-CN.md)

## 项目概览

`dual-asr-workflow` 是一个面向长音视频转写的轻量命令行工作流，可分别运行两个本地 ASR 引擎。当前版本使用 Fun-ASR-Nano 与 FireRedASR2-AED-L 完成中文语音场景验证。它负责按静音切分音频、分别运行两个模型、原样保留识别文本，并生成供人工校订的并行工作区。

仓库只包含编排代码，不包含模型权重、媒体、识别结果，也不会自动下载模型。

## 功能

- 通过 FFmpeg 提取 16 kHz 单声道音频。
- 在 15 至 58 秒范围内按静音切分，尽量避免截断句子。
- 连续讲话超过模型输入上限时使用 3 秒兜底重叠。
- FunASR 与 FireRedASR2 顺序运行，并支持断点续跑。
- 保守的 batch 默认值，降低共享显存和内存压力。
- 不恢复标点、不调用 LLM，原样输出 JSONL 和 TXT。
- 按片段对齐两份结果，建立人工校订工作区。
- 提供人名、说话人、段落、重复内容和听不清内容的双语校订指引。

## 截图

本项目是命令行工具，没有 GUI 截图。

## 安装

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

另行安装 FFmpeg，并确保 `ffmpeg`、`ffprobe` 在 `PATH` 中。FunASR、FireRedASR2 运行时与权重应按各自上游许可和说明安装；本仓库不会自动下载模型。

## 使用

下面的路径应全部位于仓库之外的私有工作目录：

```bash
dual-asr-segment --video /private/input/course.mp4 --audio /private/run/audio.wav --segments-dir /private/run/segments --manifest /private/run/manifest.jsonl
dual-asr-run-funasr --model-dir /private/models/Fun-ASR-Nano --manifest /private/run/manifest.jsonl --output-jsonl /private/run/funasr.jsonl --batch-size 1
dual-asr-run-firered --model-dir /private/models/FireRedASR2-AED-L --manifest /private/run/manifest.jsonl --output-jsonl /private/run/firered.jsonl --batch-size 1
dual-asr-render-raw --input-jsonl /private/run/funasr.jsonl --output-txt /private/run/funasr_raw.txt
dual-asr-render-raw --input-jsonl /private/run/firered.jsonl --output-txt /private/run/firered_raw.txt
dual-asr-review-workspace --funasr-jsonl /private/run/funasr.jsonl --firered-jsonl /private/run/firered.jsonl --output-jsonl /private/run/review.jsonl
```

两个模型应顺序运行。高精度场景从 batch size `1` 开始；显存紧张时使用模型包支持的 CPU 或 offload 选项。只有在本地 FunASR 快照已经过审查且确有需要时，才传入 `--trust-remote-code`。写最终稿前请阅读 [ASR 转写与人工校订指引](docs/ASR_TRANSCRIPTION_GUIDE.zh-CN.md)。

## 构建

```bash
python -m pip install -e ".[dev]"
python -m build
pytest
ruff check .
```

## 项目结构

```text
src/                   分段、原始结果渲染、并行校订、模型适配器
docs/                  中英文人工工作流指南
tests/                 不依赖模型的单元测试
.github/               CI、CodeQL 与 Dependabot 配置
```

## 路线图

- 增加 manifest 校验和音频时长诊断。
- 在不改变原始输出语义的前提下增加更多本地 ASR 适配器。
- 增加不含私人录音的可复现实例。

## 参与贡献

请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。录音、模型、转录稿、凭证和本机路径都应留在提交之外。

## 许可证

编排代码采用 [Apache License 2.0](LICENSE)。上游 ASR 项目、模型权重和 FFmpeg 分别受其自身许可证约束。

## 常见问题

**这个工作流只支持中文语音吗？** 当前适配器和现有验证覆盖中文语音；编排流程本身不绑定语言，可以在保持原始输出流程不变的前提下增加其他本地 ASR 适配器。

**会自动生成润色后的最终稿吗？** 不会。程序只生成原始证据和并行校订工作区，最终文稿由人工校订。

**会补标点或调用 LLM 吗？** 不会。

**两个模型能同时运行吗？** 共享显存时建议顺序运行。

**分段边界落在句子中间怎么办？** 使用支持重叠的原始结果渲染器，再在人工校订时合并句子，不要丢弃边界两侧内容。

## 致谢

本工作流使用 FunASR/Fun-ASR-Nano 与 FireRedASR2 的本地接口。请遵守它们各自的文档和许可证。

## 免责声明

本软件按“现状”和“可用”基础提供，不附带任何明示或默示保证。在法律允许的最大范围内，作者和贡献者不对使用或无法使用本软件造成的任何直接、间接、附带、特殊、后果性或其他损失承担责任。识别错误、数据丢失、硬件成本和合规义务等风险均由使用者自行承担。仅处理你有权处理的录音和模型资产；不得将本项目用于非法监控、冒充、骚扰或其他违法活动。
