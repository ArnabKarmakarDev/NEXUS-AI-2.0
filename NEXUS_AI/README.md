# NEXUS AI 2.0
Windows 10/11, Python 3.13 (64-bit). Open this folder in VS Code.

## Setup (PowerShell)
```
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama pull gemma3:4b
.\.venv\Scripts\python.exe main.py
```
Install Ollama first from https://ollama.com/download/windows. If it is not running, open another terminal and run `ollama serve`. Select `.venv` as VS Code interpreter. If voice dependencies fail, install the first five lines of requirements.txt separately; text and vision still work. Voice downloads Whisper base on first use. Enable microphone access in Windows settings. Speak button records six seconds and fills the input; review and Send. Windows speech uses installed system voices.

Optional cloud: set `$env:OPENAI_API_KEY = 'your-key'` in the same terminal before launching; optionally set `$env:OPENAI_MODEL = 'gpt-4o-mini'` to an available compatible model. Cloud sends recent conversation after approval, incurs API charges, and is not used for screenshots. Do not commit keys.

Try: Open calculator; show system status; search Google for Python tutorials; explain machine learning; Analyze screen. All proposed actions require approval. For typing/key actions switch to target window during four-second delay. Move mouse to top-left to trigger PyAutoGUI failsafe. Never approve an unexpected action. No arbitrary shell, file deletion or admin operations. Memory is plaintext under %LOCALAPPDATA%/NexusAI, with last 20 messages sent to model; clear via UI. Screenshots saved by screenshot action remain on disk separately. Screen analysis minimizes Nexus and sends an image only to local Ollama. Screen-derived actions are discarded. No wake word, background monitoring, general browser agent, or autonomous execution. 

## Tests
```
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m compileall -q .
```
Five core tests passed in the development environment; Windows GUI, microphone, local models and API calls require manual testing on your PC. Python 3.13 dependency installation was not verified on Windows. CPU-only inference works in principle but can be slow; 16 GB RAM recommended, 8 GB may need smaller models. Vision needs extra RAM; GPU optional. If speech dependencies fail, use text mode or a separate Python 3.12 voice environment.
