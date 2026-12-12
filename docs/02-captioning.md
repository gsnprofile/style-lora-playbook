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

This chapter sets up the tool. The art direction — what gets named and what stays silent — is yours.

## What you need

- Debian/Ubuntu Linux with an NVIDIA GPU (24 GB for this quant; smaller Qwen3-VL variants exist for smaller cards — see the [tag list](https://ollama.com/library/qwen3-vl/tags))
- `curl`, `wget`, `zstd`
- conda (or venv) for the Python environment
- Ollama **0.12.7 or newer** — Qwen3-VL support starts there, so we install the latest release
- No CUDA toolkit required: Ollama ships its own CUDA libraries, only the NVIDIA driver is needed

> **Shared GPU.** If ComfyUI runs on the same card, close it before pulling or running the model — 21 GB of weights leave little room on a 24 GB GPU.

## 1 · Create the Python environment

The Python environment is needed **specifically for the captioning prompts** — the scripts that send your prompt and images to the model. Ollama itself is a standalone Go binary and does not use Python at all.

A dedicated environment keeps the captioning toolchain separate from your other tools:

```bash
conda create -n ollama python=3.12 -y
conda activate ollama
```

If `conda activate` fails in a fresh shell, run `source ~/miniconda3/etc/profile.d/conda.sh` first.

## 2 · Install the Python client

```bash
pip install ollama
```

This client library is what the captioning script uses to talk to the server. If pip fails on SSL verification in a restricted network, point it at the system certificate bundle:

```bash
pip install ollama --cert /etc/ssl/certs/ca-certificates.crt
```

## 3 · Check zstd

Recent Ollama releases ship as `.tar.zst` archives:

```bash
which zstd || sudo apt-get install -y zstd
```

## 4 · Download and unpack Ollama

```bash
mkdir -p ~/tools/ollama && cd ~/tools/ollama

LATEST=$(curl -s https://api.github.com/repos/ollama/ollama/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
echo "Latest version: $LATEST"

wget "https://github.com/ollama/ollama/releases/download/${LATEST}/ollama-linux-amd64.tar.zst"
tar --use-compress-program=unzstd -xf ollama-linux-amd64.tar.zst
chmod +x bin/ollama
rm ollama-linux-amd64.tar.zst
./bin/ollama --version
```

This is a **portable install**: everything lives in `~/tools/ollama` (`bin/`, `lib/`), nothing is written system-wide. All commands below use `./bin/ollama`. The version must be 0.12.7 or newer — see the [releases page](https://github.com/ollama/ollama/releases).

## 5 · Start the server

In **terminal 1**:

```bash
cd ~/tools/ollama
./bin/ollama serve
```

Leave it running. Open **terminal 2**, activate the same environment, and check that the server responds:

```bash
conda activate ollama
curl http://localhost:11434/api/tags
```

A JSON response with an empty `models` list is a healthy answer at this point — no models yet.

## 6 · Pull the model

```bash
cd ~/tools/ollama
./bin/ollama pull qwen3-vl:32b-instruct-q4_K_M
./bin/ollama list
```

The download is ~21 GB; Ollama stores models under `~/.ollama`, so keep ~25 GB of disk space free.

## 7 · Smoke tests

Text first:

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Say hello in one short sentence."
```

Then vision — point it at any local image:

```bash
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Describe this image in one sentence: /path/to/test.jpg"
```

If it describes your image, the toolchain is ready.

## 8 · Free the GPU

Ollama keeps the model loaded for a few minutes after a request. Before switching back to ComfyUI or training:

```bash
./bin/ollama ps                                   # what is loaded, how much VRAM
./bin/ollama stop qwen3-vl:32b-instruct-q4_K_M    # unload, free the GPU
```

To stop the server entirely: `pkill -f 'bin/ollama serve'`.

## 9 · The captioning pass

_The exact prompt used for the Stylized House Concepts LoRA, and the batch script that runs it over the dataset, will be published in this section._

The shape of the pass:

1. the prompt tells the model what to name and what to leave unnamed — the rules from [chapter 1](01-dataset-curation.md);
2. the script walks the image folder and sends each image with that prompt through the Python client;
3. drafts land as `.txt` files next to the images;
4. you review and normalize them into the controlled vocabulary, with `in style of CH1B3` in every caption.

## Appendix · One-shot setup

The same steps as a compact sequence. Run the first block in terminal 1 — it ends with the blocking `serve`. Then run the second block in terminal 2.

```bash
# --- terminal 1 ---
conda create -n ollama python=3.12 -y
conda activate ollama
pip install ollama
which zstd || sudo apt-get install -y zstd
mkdir -p ~/tools/ollama && cd ~/tools/ollama
LATEST=$(curl -s https://api.github.com/repos/ollama/ollama/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
wget "https://github.com/ollama/ollama/releases/download/${LATEST}/ollama-linux-amd64.tar.zst"
tar --use-compress-program=unzstd -xf ollama-linux-amd64.tar.zst
chmod +x bin/ollama && rm ollama-linux-amd64.tar.zst
./bin/ollama --version
./bin/ollama serve

# --- terminal 2 ---
conda activate ollama
curl http://localhost:11434/api/tags
cd ~/tools/ollama
./bin/ollama pull qwen3-vl:32b-instruct-q4_K_M
./bin/ollama list
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Say hello in one short sentence."
./bin/ollama run qwen3-vl:32b-instruct-q4_K_M "Describe this image in one sentence: /path/to/test.jpg"
```

If something fails:

- **pip SSL error** → `pip install ollama --cert /etc/ssl/certs/ca-certificates.crt`
- **`ollama pull` SSL error** → in terminal 1, before `serve`: `export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt`
- **`address already in use` :11434** → the server is already running; check with `curl http://localhost:11434/api/tags`
- **model loads into CPU / out of memory** → close ComfyUI; `ollama ps` should show GPU

## Checklist

- [ ] `conda activate ollama` works; `pip show ollama` finds the client
- [ ] `which zstd` prints a path
- [ ] `./bin/ollama --version` shows 0.12.7+
- [ ] `serve` runs in terminal 1; `curl …/api/tags` answers in terminal 2
- [ ] `ollama list` shows `qwen3-vl:32b-instruct-q4_K_M`
- [ ] Text smoke test answers; vision smoke test describes your image
- [ ] `ollama stop` frees the GPU before ComfyUI or training
- [ ] Drafts get rewritten into your controlled vocabulary (ch. 1) — never used raw

---

**Next:** [3 · Training](03-training.md) — the ai-toolkit config, parameter by parameter.
