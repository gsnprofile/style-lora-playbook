# 2 · Captioning

**We caption with an open vision-language model: [Qwen3-VL 32B Instruct](https://ollama.com/library/qwen3-vl:32b-instruct-q4_K_M), GGUF `q4_K_M`, served locally by Ollama.** No cloud, no uploads — your references never leave the machine (studio NDAs). ~21 GB download; fits a 24 GB GPU. *GGUF* is Ollama's model format, *q4_K_M* a 4-bit quantization ([glossary](glossary.md)).

*In this case study* the model wrote the **finished captions in a single pass** — they were taken as-is. On a large dataset that is exactly the goal: encode the rules from [chapter 1](01-dataset-curation.md) in the prompt so the vision model produces the final caption itself, trigger phrase included, rather than leaving you thousands of lines to fix by hand.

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

The prompt is where your art direction becomes machine-readable. Everything from [chapter 1](01-dataset-curation.md) — name what must not bake into the style, never name the style itself, keep the trigger in every line — has to be written down as instructions. **There is no universal prompt: you write one for your own material.**

### Write your own prompt

Encode five things:

1. **What the model is looking at** — one sentence about your dataset, without naming the style.
2. **What to describe, in order** — subject and scale, regional/structural features, elements and props, environment and composition, mood, shape language, materials and wear.
3. **What is forbidden** — style words (`painterly`, `concept art`, `anime`, `render`), invisible sides and interiors, the neutral background, quality judgments (`beautiful`, `masterpiece`).
4. **Output language** — state it explicitly. The prompt itself can be in any language you think in: the CH1B3 prompt is written in Russian and demands English captions.
5. **Formats and the trigger** — narrative / list / simple, each ending with `in style of YOUR_TOKEN`.

The case-study prompt is published as-is: [`prompt.txt`](../case-study/Stylized_Houses_Concepts_LoRA/Captioning_Prompt.txt). Read it as a reference, not a template to copy blindly — its rules describe *architecture*; yours will describe something else.

### Create the script

Put a `captioner.py` next to your prompt — the case-study version is [`captioning/captioner.py`](../case-study/ch1b3-arch/captioning/captioner.py). It walks a folder, sends each image with the prompt through the Python client, and writes a `.txt` beside every image. The caption must be named **exactly like its image** (`house_001.jpg` → `house_001.txt`) — ai-toolkit pairs them by filename, and the script handles this for you.

```bash
conda activate ollama
python captioner.py qwen3-vl:32b-instruct-q4_K_M ~/Path-to/Your-Dataset-Folder
```

What to change for your dataset:

| In the script | Change to |
|---|---|
| `TOKEN` | your trigger token |
| `PROMPT_TEMPLATE` | your prompt |
| `FORMATS` / `PATTERN` | your format mix (CH1B3: ~50/30/20, deterministic) |
| `MAX_SIDE` | downscale limit — 1024 was enough to read signage here |

Design details worth keeping:

- **Resume-safe** — images whose `.txt` already contains the trigger are skipped, so a stopped run continues.
- **Nothing is lost** — an existing `.txt` (e.g. tagger output) is renamed to `.tags.txt`, not overwritten.
- **Trigger guaranteed** — appended automatically if the model forgot it.
- **Deterministic formats** — the mix comes from a fixed pattern, not randomness, so a re-run is reproducible.

## Checklist

- [ ] env active; `pip show ollama` finds the client; `--version` ≥ 0.12.7
- [ ] `serve` in terminal 1; `api/tags` answers in terminal 2; model in `list`
- [ ] text + vision smoke tests pass
- [ ] `ollama stop` frees the GPU before ComfyUI
- [ ] every `.txt` named exactly like its image (`house_001.jpg` → `house_001.txt`)
- [ ] spot-check the output: vocabulary consistent, trigger in every caption

Your dataset is ready — every image has its caption, and the decisions that matter most are already made. Time to train.

---

**Next:** [3 · Training](03-training.md) — the ai-toolkit config, parameter by parameter.
