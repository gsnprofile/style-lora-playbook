# 4 · Inference

## 1 · Let an LLM write your prompt

The LoRA learned to connect words to visuals through **your captions**. Prompting in that same vocabulary hits the associations the model actually built — free-form prompting does not.

So do not write the prompt from scratch. After captioning, collect every caption into one file:

```bash
find /path/to/dataset -name "*.txt" -exec cat {} + > all_captions.txt
```

Load that file into a capable LLM — Qwen4-Max, for example — and ask it to write the prompt:

```text
These are the captions of a LoRA training dataset.
Write a prompt describing [YOUR SUBJECT] using only the vocabulary,
phrasing patterns and level of detail found in these captions.
End the prompt with: in style of [YOUR_TOKEN]
```

The LLM now speaks the language of your dataset. It can describe subjects that were never in it — using the words the model was trained to understand. That prompt goes straight into the workflow.

## 2 · The workflow

https://github.com/user-attachments/assets/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

*The full pass in ComfyUI: load the workflow, plug in the LoRA, prompt from the caption vocabulary, generate.*

The template: [`ch1b3_comfyui.json`](../case-study/ch1b3-arch/workflow/ch1b3_comfyui.json). Drag the file onto the ComfyUI canvas and install any missing custom nodes (ComfyUI-Manager → Install Missing Custom Nodes).

What to set:

- **LoRA slot** — your adapter, not the case-study one
- **Positive prompt** — the LLM-written prompt, trigger phrase at the end
- **Seed** — fix it while you compare; walk it only when you want variety
- **Sampler settings** — Raw needs real CFG and a full step count (the case study sampled at CFG 4 / 50 steps); Turbo runs at low CFG and far fewer steps

If the adapter fails to load, check `save_format` in your training config against what your loader expects.

## 3 · The generalization test

Do not validate the LoRA on subjects it was trained on — that only proves memorization. **Generate something the dataset never contained.**

The [chapel in the README](../README.md) is exactly this test: an Orthodox chapel, a subject absent from the training set, rendered in the learned visual language.

Look for:

- does the style survive on an unseen subject?
- do the shape language, palette and texture detail carry over?
- or does the model drag the subject back toward what it saw in training?

If the style holds — the adapter learned the style, not the pixels. If it collapses, or the subject drifts back, the fix is in the dataset rather than in the sampler: separate style from subject ([chapter 1](01-dataset-curation.md)) and retrain.

## Checklist

- [ ] All captions collected into one file and given to an LLM
- [ ] Prompt written from the caption vocabulary, trigger at the end
- [ ] Workflow loaded, your LoRA plugged in, missing nodes installed
- [ ] Seed fixed for comparison
- [ ] Test subject is **absent** from the dataset
- [ ] Style holds on that subject — that is the result that matters

If the style survives a subject it has never seen, you have preserved a visual language — not a folder of images.


# 4 · Inference

The workflow template: [`ch1b3_comfyui.json`](../case-study/ch1b3-arch/workflow/ch1b3_comfyui.json). Load it, plug in your LoRA, prompt from the caption vocabulary.

https://github.com/user-attachments/assets/a1f65949-342c-423b-a8e6-bb2097548ce1

*The full pass: load the workflow, plug in your LoRA, prompt from the caption vocabulary, generate.*


