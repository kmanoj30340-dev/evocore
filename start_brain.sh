#!/data/data/com.termux/files/usr/bin/bash
~/llama.cpp/build/bin/llama-server \
  -m ~/evocore/models/qwen2.5-coder-1.5b.gguf \
  --host 127.0.0.1 \
  --port 8080 \
  -t 4 \
  -c 2048
