# Parts made by others

None of these are included in this folder. The setup downloads them from their makers, and each keeps its own license.

| Part | Used for | License |
|---|---|---|
| [Three.js](https://github.com/mrdoob/three.js) | 3D drawing. It is built into the engine on your Mac. | MIT |
| [Vite](https://github.com/vitejs/vite) | Building the engine | MIT |
| [Playwright](https://github.com/microsoft/playwright) | Driving Chrome to capture frames | Apache 2.0 |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Character and basic narrator voices | Apache 2.0 |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Running Kokoro | MIT |
| [phonemizer](https://github.com/bootphon/phonemizer) and [eSpeak NG](https://github.com/espeak-ng/espeak-ng) | Pronunciation, installed with kokoro-onnx | GPL 3.0 |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) and its base.en model | Word timing | MIT |
| [Qwen3-TTS 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base), [8-bit MLX copy](https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit) | Human-sounding narrators (optional) | Apache 2.0 |
| [MLX](https://github.com/ml-explore/mlx) and [mlx-audio](https://github.com/Blaizzy/mlx-audio) | Running Qwen3-TTS | MIT |
| FFmpeg, Node.js, Python, Google Chrome, Claude Code | You install these yourself | Their own terms |

The four short recordings in `studio/voices/` are synthetic. They were designed from written descriptions with Qwen3-TTS and are not recordings of a person.
