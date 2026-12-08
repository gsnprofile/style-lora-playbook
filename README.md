<div align="center">

# Style LoRA Playbook

**Preserve a visual style. Replicate it faithfully.**
A practical LoRA training method for working 2D artists — concept art, matte painting, illustration.

[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-blue)](LICENSE)
[![Trainer](https://img.shields.io/badge/trainer-ostris%2Fai--toolkit-orange)](https://github.com/ostris/ai-toolkit)
[![Release: method only](https://img.shields.io/badge/release-method%20only%20·%20no%20weights-lightgrey)](#rights--ethics)

English | [Русский](README.ru.md)

<!-- ![hero](assets/hero.jpg) -->

</div>

---

## Who is this for

You are a 2D artist in the industry. A project or a studio has a visual style
that must stay consistent — across shots, episodes, artists and iterations.
This guide shows how to capture that style in a LoRA and reproduce it at
production quality, under your art direction.

No ML background required. Every term is explained in artist language
([glossary](docs/glossary.md)), every step is demonstrated on a real project - **Train lokr for a Stylized Houses Concepts**.

## The method

<!-- ![pipeline](assets/pipeline.png) -->

| Stage | Chapter | The artist's question it answers |
|---|---|---|
| 1 · Curate | [Dataset curation](docs/01-dataset-curation.md) | What should my dataset look like — and how big? |
| 2 · Caption | [Captioning](docs/02-captioning.md) | How do I make the model controllable with words? |
| 3 · Train | [Training](docs/03-training.md) | Which settings actually matter, and why? |
| 4 · Generate | [Inference](docs/04-inference.md) | How do I use it in real production work? |
| 5 · Iterate | [Evaluation & v2](docs/05-evaluation-iteration.md) | Is it good? What do I fix — the data or the knobs? |

The core idea: A LoRA that can only reproduce its training images is a badly trained LoRA. A dataset should teach the **essence of a style** or character, not copy pixels.

## The worked example: Stylized Houses Concepts LoRA

Every chapter is demonstrated on a complete training run — stylized architecture concepts:

- ~1,600 reference images, hand-designed caption vocabulary
- Krea 2 Raw + ostris/ai-toolkit, train on a single NVIDIA H100 (80 GB)
- ComfyUI workflow with additional Noise Injection runs on RTX 4090 (24 GB)

**This is a method publication: no weights and no dataset images are distributed.**
The case study was a personal technical study on third-party reference art —
see [Rights & ethics](#rights--ethics). What you get instead are reusable artifacts:

| Artifact | What it gives you |
|---|---|
| [Training config](case-study/ch1b3-arch/config/ch1b3_krea2_raw.yaml) | a proven starting point for your own run |
| [ComfyUI workflow](case-study/ch1b3-arch/workflow/ch1b3_comfyui.json) | a template — plug in your own LoRA |
| [Caption examples](case-study/ch1b3-arch/captions/) | the vocabulary design, as text |
| [Prompts + seeds](case-study/ch1b3-arch/prompts.md) | how the result gallery was produced |

<!-- ![before/after](assets/before_after.jpg) -->
???*Same prompt, same seed — base model vs. LoRA. Outputs are shown solely to document the method.*???

## How to use this playbook

1. Read [ch.1](docs/01-dataset-curation.md)–[ch.2](docs/02-captioning.md): curate and caption material **you own or have licensed**
2. Adapt the [config](case-study/ch1b3-arch/config/ch1b3_krea2_raw.yaml) to your dataset — ch.3 tells you which parameter matter
3. Train, then pick a checkpoint with the fixed-seed tests from [ch.5](docs/05-evaluation-iteration.md)
4. Load the [workflow template](case-study/ch1b3-arch/workflow/ch1b3_comfyui.json), plug in your LoRA: generate → paintover

## What this guide is not

- Not a survey of every trainer and model — one proven path, explained deeply
- Not a list of prompt tricks — control comes from dataset design, not prompting
- Not a model release — no weights, no dataset images; the method and templates only

## Rights & ethics

- **For your production work:** train only on material you created or have the rights to use. Respect studio NDAs and client agreements — checklist in [chapter 1](docs/01-dataset-curation.md).
- **About the case study:** **Stylized Houses Concepts LoRA** was trained on third-party concept art collected from public sources, as a personal technical study. Neither the dataset nor the trained weights are published; generated outputs are shown only to document how the method works.
- Replicating a recognizable style of another artist carries ethical and legal questions — weigh them before any commercial use.

## Reproducibility

| | |
|---|---|
| Base model | Krea 2 Raw (LoRA transfers to Turbo) |
| Trainer | ostris/ai-toolkit @ `<commit>` |
| Hardware | 1× RTX 4090, 24 GB · `<steps>` steps · ~`<hours>` h |
| ComfyUI | `<version>`, custom nodes pinned |

The exact run is not publicly reproducible — the dataset is not redistributed.
The config and workflow are provided as templates for your own data.

## License

- Guide, images, configs, workflows: [CC BY 4.0](LICENSE)
- No model weights or dataset images are distributed by the author

## Citation

```bibtex
@misc{gsnprofile2026styleloraplaybook,
  author = {gsnprofile},
  title  = {Style LoRA Playbook: A Training Method for 2D Artists},
  year   = {2026},
  url    = {https://github.com/gsnprofile/style-lora-playbook}
}
```

## Acknowledgements

[ostris/ai-toolkit](https://github.com/ostris/ai-toolkit) · [ComfyUI](https://github.com/comfyanonymous/ComfyUI) · [Krea](https://huggingface.co/krea)
