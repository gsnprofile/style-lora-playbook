<div align="center">

# Style LoRA Playbook

**Train a diffusion model to speak your visual language.**
A practical method for working 2D artists — concept art, matte painting, illustration.

[![Case study on HF](https://img.shields.io/badge/%F0%9F%A4%97%20Case%20study-CH1B3%20LoRA-yellow)](https://huggingface.co/gsnprofile/arch_concepts)
[![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-blue)](LICENSE)
[![Trainer](https://img.shields.io/badge/trainer-ostris%2Fai--toolkit-orange)](https://github.com/ostris/ai-toolkit)

English | [Русский](README.ru.md)

<!-- ![hero](assets/hero.jpg) -->

</div>

---

## Who is this for

You are a 2D artist in the industry. You have a coherent body of work — your own
portfolio or a licensed studio library — and you want a model that produces
concepts **in that exact visual language**, on demand, under your art direction.

No ML background required. Every term is explained in artist language
([glossary](docs/glossary.md)), every step is demonstrated on a real project,
including the failures.

## The method

<!-- ![pipeline](assets/pipeline.png) -->

| Stage | Chapter | The artist's question it answers |
|---|---|---|
| 1 · Curate | [Dataset curation](docs/01-dataset-curation.md) | What should my dataset look like — and how big? |
| 2 · Caption | [Captioning](docs/02-captioning.md) | How do I make the model controllable with words? |
| 3 · Train | [Training](docs/03-training.md) | Which settings actually matter, and why? |
| 4 · Generate | [Inference](docs/04-inference.md) | How do I use it in real production work? |
| 5 · Iterate | [Evaluation & v2](docs/05-evaluation-iteration.md) | Is it good? What do I fix — the data or the knobs? |

The core idea: **a LoRA is not "prompt magic" — it is a dataset design problem.**
80% of the result is decided before training starts.

## The worked example: CH1B3

Every chapter is demonstrated on a complete, reproducible training run:

- ~1,600 stylized architecture concepts, hand-designed caption vocabulary
- Krea 2 Raw + ostris/ai-toolkit, a single RTX 4090 (24 GB)
- Trigger: `in style of CH1B3` · Weights: [gsnprofile/arch_concepts](https://huggingface.co/gsnprofile/arch_concepts)

<!-- ![before/after](assets/before_after.jpg) -->
*Same prompt, same seed — base model vs. LoRA.*

All artifacts are in [`case-study/ch1b3-arch/`](case-study/ch1b3-arch/):
the [config](case-study/ch1b3-arch/config/ch1b3_krea2_raw.yaml), the
[ComfyUI workflow](case-study/ch1b3-arch/workflow/ch1b3_comfyui.json),
real [caption examples](case-study/ch1b3-arch/captions/) and
[prompts + seeds](case-study/ch1b3-arch/prompts.md) for every image in this repo.

## Quick start — try the example in 5 minutes

1. Download the LoRA from [Hugging Face](https://huggingface.co/gsnprofile/arch_concepts) into `ComfyUI/models/loras/`
2. Drag [`ch1b3_comfyui.json`](case-study/ch1b3-arch/workflow/ch1b3_comfyui.json) into ComfyUI
3. Install missing custom nodes (list inside the case study)
4. Start the prompt with `in style of CH1B3`, use the vocabulary from [prompts.md](case-study/ch1b3-arch/prompts.md)

Then read the guide and train **your own** style on **your own** material.

## What this guide is not

- Not a survey of every trainer and model — one proven path, explained deeply
- Not a list of prompt tricks — control comes from dataset design, not prompting
- The case-study dataset is **not** redistributed — only the method and a few examples

## Rights & ethics

Train on work you created or have the rights to use. Respect studio NDAs and
client agreements. The guide includes a checklist for this in
[chapter 1](docs/01-dataset-curation.md).

## Reproducibility

| | |
|---|---|
| Base model | Krea 2 Raw (LoRA transfers to Turbo) |
| Trainer | ostris/ai-toolkit @ `<commit>` |
| Hardware | 1× RTX 4090, 24 GB · `<steps>` steps · ~`<hours>` h |
| ComfyUI | `<version>`, custom nodes pinned |

## License

- Guide, images, configs, workflows: [CC BY 4.0](LICENSE)
- LoRA weights: on Hugging Face, subject to the Krea 2 base model license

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
