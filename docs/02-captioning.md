# 2 · Captioning

**We caption with an open vision-language model: [Qwen3-VL 32B Instruct](https://ollama.com/library/qwen3-vl:32b-instruct-q4_K_M), GGUF quantization `q4_K_M`, running locally through Ollama.**

No cloud API, no keys, no uploads: your reference material never leaves your machine — which matters when you work under studio NDAs. The model download is ~21 GB and fits on a 24 GB GPU such as an RTX 4090.

> In artist language: *GGUF* is the model file format Ollama uses; *q4_K_M* is a 4-bit quantization — a compression that trades a little precision for much less VRAM. See the [glossary](glossary.md).

## How this fits the method

A vision model writes **drafts**, not finished captions. The rules from [chapter 1](01-dataset-curation.md) still govern everything:

- the model describes what it sees;
- you rewrite the drafts into your **controlled vocabulary**;
- the trigger phrase goes into **every** caption;
- anything that must not bake into the style gets named; anything that should bake in stays unnamed.

This chapter sets up the tool. The captioning pass itself is where your art direction does the work.

## What you need

- Debian/Ubuntu Linux with an NVIDIA GPU (24 GB for this quant; smaller Qwen3-VL variants exist for smaller cards — see the [tag list](https://ollama.com/library/qwen3-vl/tags))
- `curl`, `wget`, `zstd`
- a Python environment (venv or conda) for the client library
- Ollama **0.12.7 or newer** — Qwen3-VL support starts there, so we install the latest release

## 1 · Check zstd

Recent Ollama releases ship as `.tar.zst` archives. Check the unpacker:

```bash
which zstd
```

If it prints nothing:

```bash
sudo apt install zstd
```

## 2 · Download Ollama

Browse the [releases page](https://github.com/ollama/ollama/releases) or fetch the latest tag automatically:

```bash
# Get the latest version via the GitHub API
LATEST=$(curl -s https://api.github.com/repos/ollama/ollama/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
echo "Latest version: $LATEST"

# Download
wget "https://github.com/ollama/ollama/releases/download/${LATEST}/ollama-linux-amd64.tar.zst"
```

## 3 · Unpack and verify

```bash
tar --use-compress-program=unzstd -xf ollama-linux-amd64.tar.zst
```

```bash
chmod +x bin/ollama
rm ollama-linux-amd64.tar.zst
./bin/ollama --version
```

This is a **portable install**: everything lives in the current folder (`bin/`, `lib/`), nothing is written system-wide. All commands below use `./bin/ollama`.

## 4 · Install the Python client

Activate your Python environment first (venv or conda), then:

```bash
pip install ollama
```

The client library is what the batch-captioning script will use to talk to the server.

## 5 · Start the server

In **terminal 1**:

```bash
./bin/ollama serve
```

Leave it running. Open **terminal 2** and activate the same Python environment there — all further commands happen in terminal 2.

Check that the server responds:

```bash
curl http://localhost:11434/api/tags
```

A JSON response with an empty `models` list is a healthy answer at this point — no models yet.

## 6 · Pull the model

```bash
./bin/ollama pull qwen3-vl:32b-instruct-q4_K_M
./bin/ollama list
```

The download is ~21 GB; Ollama stores models under `~/.ollama`, so keep ~25 GB of disk space free. On a 24 GB card, close other VRAM-heavy applications before running it.

## 7 · Smoke test

Text first:

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Say hello in one short sentence."
```

Then vision — point it at any local image:

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Describe this image in one sentence: /path/to/test.jpg"
```

If it describes your image, the toolchain is ready.

## Checklist

- [ ] `which zstd` prints a path
- [ ] `./bin/ollama --version` shows 0.12.7+
- [ ] `ollama serve` runs in terminal 1; `curl …/api/tags` answers in terminal 2
- [ ] `ollama list` shows `qwen3-vl:32b-instruct-q4_K_M`
- [ ] Text smoke test answers; vision smoke test describes your image
- [ ] Drafts get rewritten into your controlled vocabulary (ch. 1) — never used raw

---

**Next:** [3 · Training](03-training.md) — the ai-toolkit config, parameter by parameter.
