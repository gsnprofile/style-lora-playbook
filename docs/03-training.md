# 3 · Training

Training runs on [ostris/ai-toolkit](https://github.com/ostris/ai-toolkit) — an open-source trainer with Krea 2 support out of the box, where a single YAML file describes the whole run. The complete config for this run: [`krea2_config.yaml`](../case-study/Stylized_Houses_Concepts_LoRA/krea2_aitoolkit_config.yaml). This chapter walks through the parameters that matter, in the order you should think about them.

**Hardware:** a single NVIDIA H100 (80 GB). **Adapter:** LoKr (`network.type: lokr`) — a Kronecker-factorized relative of LoRA; the method is the same, only the `network` block differs.

## 1 · Use a low learning rate

```yaml
lr: 0.00005   # 5e-5
```

Style is a nuance, not a new concept. A low LR moves the weights gently and keeps the base model's knowledge intact; a high one burns the style in faster but deforms structure and overfits sooner. If the style is not arriving, add steps before you add LR.

## 2 · Feed four images per step

```yaml
batch_size: 2
gradient_accumulation: 2
```

Effective batch = `batch_size × gradient_accumulation` = **4**. Two micro-batches of two images are accumulated into one optimizer step: the update sees four images (steadier, less noisy gradient), while peak VRAM stays at two.

## 3 · Base model: Krea 2 Raw, no adapter

```yaml
name_or_path: "krea/Krea-2-Raw"
arch: "krea2"
```

Train on **Raw**, the undistilled base — no training adapter. Turbo is a distilled model and needs a separate training adapter to be trained on directly; a LoRA trained on Raw works on Turbo at inference anyway. Train on Raw, generate on either.

## 4 · For maximum quality

| Parameter | Value | What it does |
|---|---|---|
| `lokr_full_rank` | `true` | Keeps the Kronecker factors full-rank instead of thinning them further — maximum fidelity of the adapter, at the cost of more parameters and VRAM |
| `lokr_factor` | `8` | Target size of the Kronecker blocks — how each weight matrix is split into its two factors |
| `optimizer` | `adamw` | **Not `adamw8bit`.** Full-precision optimizer states; 8-bit variants save memory by quantizing them, which costs update precision |
| `quantize` | `false` | Transformer weights stay full precision. The `qtype: qfloat8` line sits in the config but is **inert** while this is false |
| `quantize_te` | `false` | Same for the text encoder; `qtype_te` is inert too |
| `timestep_type` | `linear` | How training timesteps are sampled across the noise schedule — linear covers it evenly |
| `content_or_style` | `content` | **`content`** when the dataset is concepts (one coherent subject family, like architecture). **`style`** when you train a pure style and the dataset holds objects of different types |
| `trigger_word` | `null` | The trigger phrase is already written into every caption (ch. 2). Setting it here would append it a second time |
| `train_text_encoder` | `false` | Do not train the text encoder for styles — it shifts word meanings and overfits concepts; the style belongs in the image model |

## 5 · Schedule and memory strategy

| Parameter | Value | What it does |
|---|---|---|
| `lr_scheduler` | `cosine` | LR decays along a cosine curve — coarse moves early, fine settling late |
| `low_vram` | `false` | Memory-saving mode off; the card holds the whole model |
| `layer_offloading` | `false` | No offloading of layers to CPU RAM — offloading trades speed for VRAM. The two `*_percent` values are inert with it off |
| `unload_text_encoder` | `true` | Drop the text encoder from VRAM once its embeddings are cached, freeing room for the transformer |
| `cache_text_embeddings` | `true` | Encode captions once and reuse them — this is what makes unloading the text encoder possible |

## 6 · Memory and throughput — fitting into 80 GB

| Parameter | Value | What it does |
|---|---|---|
| `num_workers` | `4` | Data-loader processes preparing batches in parallel |
| `prefetch_factor` | `4` | Batches each worker prepares ahead of time |
| `pin_memory` | `true` | Page-locked host memory for faster transfers to the GPU |
| `gradient_checkpointing` | `true` | The real memory saver: recompute activations during the backward pass instead of storing them — trades compute for VRAM |

The first three keep the GPU fed; the last one is what actually buys memory.

## 7 · Compilation

| Parameter | Value | What it does |
|---|---|---|
| `compile` | `true` | `torch.compile` speed-up |
| `block_compile` | `true` | Compile the transformer blocks |
| `compile_mode` | `"default"` | Balanced compilation strategy |
| `compile_dynamic` | `true` | Handle varying shapes without recompiling for each one |
| `compile_fullgraph` | `false` | Allow graph breaks instead of demanding one unbroken graph — safer compatibility |

Expect the first steps to be slow while compilation warms up; judge speed after that.

## 8 · Blank prompt preservation

```yaml
blank_prompt_preservation: false
```

Off in this run. The knob anchors the base model's empty-prompt behaviour during training; here the unconditional path is already exercised by `caption_dropout_rate: 0.05`.

## 9 · One seed, so results are comparable

```yaml
seed: 42
walk_seed: false
sample_every: 250   # = save_every
```

`walk_seed: false` keeps the same seed for every sample batch. Combined with `sample_every` matching `save_every`, each checkpoint gets its own grid of the same prompts at the same seed — the only thing changing is the training. This is what makes checkpoint selection a decision instead of a guess.

## 10 · Which checkpoints were actually good

The run was 3,500 steps. The usable adapters came at **1500, 2250 and 2500** — not at the end.

Lay the samples out as a strip (one prompt per row, checkpoints as columns) and pick the last one before the style starts to burn in. The final save is not automatically the best one.

## Checklist

- [ ] Low LR; add steps before adding LR
- [ ] Effective batch = batch × accumulation, computed consciously
- [ ] Raw base, no training adapter
- [ ] `content_or_style` matches your dataset: concepts vs. mixed-object style
- [ ] `trigger_word: null` because captions already carry it
- [ ] Text encoder frozen; embeddings cached and TE unloaded
- [ ] Memory flags match your GPU (inert `qtype` values understood)
- [ ] Fixed seed, `sample_every` = `save_every`
- [ ] Checkpoint chosen from the sample strip — not the last save

---

**Next:** [4 · Inference](04-inference.md) — the ComfyUI workflow, node by node.
