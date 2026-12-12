# 2 · Captioning

**We caption with an open vision-language model: [Qwen3-VL 32B Instruct](https://ollama.com/library/qwen3-vl:32b-instruct-q4_K_M), GGUF `q4_K_M`, served locally by Ollama.** No cloud, no uploads — your references never leave the machine (studio NDAs). ~21 GB download; fits a 24 GB GPU. *GGUF* is Ollama's model format, *q4_K_M* a 4-bit quantization ([glossary](glossary.md)).

The model writes **drafts**, not finished captions: you rewrite them into your controlled vocabulary, keep the trigger in every line, and name what must not bake into the style — the rules from [chapter 1](01-dataset-curation.md).

**Needs:** Debian/Ubuntu + NVIDIA GPU (24 GB here; [smaller quants](https://ollama.com/library/qwen3-vl/tags) for smaller cards), `curl`/`wget`/`zstd`, conda or venv, Ollama **0.12.7+**. No CUDA toolkit — Ollama ships its own, only the driver. **Close ComfyUI if it shares the card.**

## 1 · Python environment + client

The env is needed **specifically for the captioning prompts** — the scripts that send prompt + images to the model. Ollama itself is a Go binary and uses no Python.

```bash
conda create -n ollama python=3.12 -y
conda activate ollama
pip install ollama
```

If `conda activate` fails: `source ~/miniconda3/etc/profile.d/conda.sh`. On SSL errors: `pip install ollama --cert /etc/ssl/certs/ca-certificates.crt`.

## 2 · Ollama binary (portable)

```bash
which zstd || sudo apt-get install -y zstd
mkdir -p ~/tools/ollama && cd ~/tools/ollama
LATEST=$(curl -s https://api.github.com/repos/ollama/ollama/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
wget "https://github.com/ollama/ollama/releases/download/${LATEST}/ollama-linux-amd64.tar.zst"
tar --use-compress-program=unzstd -xf ollama-linux-amd64.tar.zst
chmod +x bin/ollama && rm ollama-linux-amd64.tar.zst
./bin/ollama --version    # 0.12.7+
```

Everything lives in `~/tools/ollama`; nothing system-wide. Manual download: [releases](https://github.com/ollama/ollama/releases).

## 3 · Server + model

**Terminal 1** — leave running:

```bash
cd ~/tools/ollama && ./bin/ollama serve
```

**Terminal 2:**

```bash
conda activate ollama
curl http://localhost:11434/api/tags     # healthy answer: {"models":[]}
cd ~/tools/ollama
./bin/ollama pull qwen3-vl:32b-instruct-q4_K_M    # ~21 GB → ~/.ollama
./bin/ollama list
```

`address already in use` → the server is already up. Pull SSL error → `export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt` in terminal 1 before `serve`.

## 4 · Smoke tests

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Say hello in one short sentence."
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Describe this image in one sentence: /path/to/test.jpg"
```

It describes your image → the toolchain is ready.

## 5 · Free the GPU

The model stays loaded a few minutes after a request. Before ComfyUI or training:

```bash
./bin/ollama ps                                   # what's loaded, VRAM
./bin/ollama stop qwen3-vl:32b-instruct-q4_K_M    # unload
```

Server off entirely: `pkill -f 'bin/ollama serve'`. Model loads into CPU / OOM → ComfyUI is still holding VRAM.

## 6 · The captioning pass

_The exact prompt used for the Stylized House Concepts LoRA and the batch script will be published in this section._ The shape: the prompt tells the model what to name and what to leave unnamed (ch. 1) → a script walks the image folder and sends each image through the Python client → `.txt` drafts land next to the images → you normalize them into the controlled vocabulary, `in style of CH1B3` in every caption.

## Checklist

- [ ] env active; `pip show ollama` finds the client; `--version` ≥ 0.12.7
- [ ] `serve` in terminal 1; `api/tags` answers in terminal 2; model in `list`
- [ ] text + vision smoke tests pass
- [ ] `ollama stop` frees the GPU before ComfyUI
- [ ] drafts rewritten into the controlled vocabulary — never used raw

---

**Next:** [3 · Training](03-training.md) — the ai-toolkit config, parameter by parameter.
