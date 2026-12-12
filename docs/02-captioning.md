# 2 · Captioning

**We caption with an open vision-language model: [Qwen3-VL 32B Instruct](https://ollama.com/library/qwen3-vl:32b-instruct-q4_K_M), GGUF quantization `q4_K_M`, running locally through Ollama.** No cloud, no keys, no uploads — reference material never leaves your machine, which matters under studio NDAs. The model is ~21 GB and fits on a 24 GB GPU such as an RTX 4090.

> *GGUF* is the model file format Ollama uses; *q4_K_M* is a 4-bit quantization — compression that trades a little precision for much less VRAM. See the [glossary](glossary.md).

## How this fits the method

A vision model writes **drafts**, not finished captions. The rules from [chapter 1](01-dataset-curation.md) still govern:

- you rewrite the drafts into your **controlled vocabulary**;
- the trigger phrase goes into **every** caption;
- what must not bake into the style gets named; what should bake in stays unnamed.

The Python environment in this chapter exists only for the captioning scripts; Ollama itself is a standalone Go binary. Ollama must be **0.12.7+** — Qwen3-VL support starts there.

## 1 · Python environment

```bash
conda create -n ollama python=3.12 -y
conda activate ollama
pip install ollama
```

If pip fails on SSL in a restricted network, use the system certificate bundle: `pip install ollama --cert /etc/ssl/certs/ca-certificates.crt`.

## 2 · Install Ollama

```bash
which zstd || sudo apt-get install -y zstd
mkdir -p ~/tools/ollama && cd ~/tools/ollama

LATEST=$(curl -s https://api.github.com/repos/ollama/ollama/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
wget "https://github.com/ollama/ollama/releases/download/${LATEST}/ollama-linux-amd64.tar.zst"
tar --use-compress-program=unzstd -xf ollama-linux-amd64.tar.zst
chmod +x bin/ollama && rm ollama-linux-amd64.tar.zst
./bin/ollama --version
```

Portable install in `~/tools/ollama` — nothing system-wide; all commands use `./bin/ollama`.

## 3 · Start the server, pull, test

In **terminal 1**:

```bash
cd ~/tools/ollama
./bin/ollama serve
```

In **terminal 2**:

```bash
conda activate ollama
curl http://localhost:11434/api/tags
cd ~/tools/ollama
./bin/ollama pull qwen3-vl:32b-instruct-q4_K_M
./bin/ollama list
```

Smoke tests — text first, then vision with any local image:

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Say hello in one short sentence."
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Describe this image in one sentence: /path/to/test.jpg"
```

Ollama keeps the model loaded for a few minutes after a request. Free the GPU before ComfyUI or training:

```bash
./bin/ollama stop qwen3-vl:32b-instruct-q4_K_M    # unload, free VRAM
pkill -f 'bin/ollama serve'                        # stop the server entirely
```

## 4 · The captioning pass

_The exact prompt used for the Stylized House Concepts LoRA, and the batch script that runs it over the dataset, will be published in this section._

Shape of the pass: the prompt tells the model what to name and what to leave unnamed (chapter 1 rules); the script walks the image folder through the Python client; drafts land as `.txt` files next to the images; you normalize them into the controlled vocabulary, with `in style of CH1B3` in every caption.

## Checklist

- [ ] `conda activate ollama` works; `pip show ollama` finds the client
- [ ] `./bin/ollama --version` shows 0.12.7+
- [ ] `serve` runs in terminal 1; `curl …/api/tags` answers in terminal 2
- [ ] `ollama list` shows the model; text and vision smoke tests pass
- [ ] GPU freed before ComfyUI or training
- [ ] Drafts rewritten into your controlled vocabulary (ch. 1) — never used raw

---

**Next:** [3 · Training](03-training.md) — the ai-toolkit config, parameter by parameter.
