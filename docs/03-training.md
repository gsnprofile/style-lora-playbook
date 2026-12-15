# 3 · Training

The full config for the case study is [`ch1b3_krea2_raw.yaml`](../case-study/ch1b3-arch/config/ch1b3_krea2_raw.yaml). This chapter explains what each block does and which knobs you actually need to touch.

> **The adapter is LoKr, not vanilla LoRA.** LoRA writes a correction to each weight matrix as a product of two thin matrices. LoKr writes it as a *Kronecker product* — a grid-like composition of two small blocks — reaching a high effective rank from very few parameters. Everything in this guide applies to both; only the `network` block differs.

**Hardware for this run:** a single NVIDIA H100 (80 GB). That is why quantization, low-VRAM mode and layer offloading are all **off** — this is a "big GPU" config. A 24 GB translation is at the bottom.

## The run in numbers

| | |
|---|---|
| Images | 1,633 (one caption each) |
| Effective batch | 2 × 2 = **4** |
| Steps | 3,500 |
| Image presentations | 3,500 × 4 = 14,000 → **≈ 8.6 epochs** |
| Checkpoints | every 250 → **14 saves**, all kept (limit 16) |
| Sample batches | every 250 → 14 × 5 prompts = **70 images**, fixed seed |

Do this arithmetic for your own dataset before you start — it tells you how many times the model will see each image.

## Job & process

| Parameter | Value | What it does |
|---|---|---|
| `job` | `extension` | ai-toolkit job type; a training run is an "extension" job |
| `name` | `arch_concepts_k2_v1` | run name; becomes the output folder and file prefix |
| `type` | `diffusion_trainer` | the trainer process |
| `training_folder` | `/opt/.../output` | where checkpoints and samples land — **set your own path** |
| `device` | `cuda` | GPU |
| `trigger_word` | `null` | **deliberately empty**: every caption already ends with `in style of CH1B3` (ch. 2). Setting it here would append the phrase a second time |
| `performance_log_every` | `10` | how often to log speed/VRAM |

## Network — the adapter itself

| Parameter | Value | What it does |
|---|---|---|
| `type` | `lokr` | Kronecker-factorized adapter (see note above) |
| `linear` | `64` | rank of the linear decomposition |
| `linear_alpha` | `64` | alpha; the update is scaled by `alpha / rank` — here 1.0 |
| `lokr_factor` | `8` | target size of the Kronecker blocks; smaller = more, smaller blocks |
| `lokr_full_rank` | `true` | keep the Kronecker factors full-rank instead of thinning them further |
| `ignore_if_contains` | `[]` | layer-name filter — layers matching these strings are skipped |

Rank is **capacity**, not quality: more capacity learns more but overfits sooner. With `lokr_full_rank: true` the factorization behaves differently from a plain LoRA of the same number — don't equate "64" across the two. Your training log prints the actual parameter count; trust that number, not the rank alone.

## Dataset

| Parameter | Value | What it does |
|---|---|---|
| `folder_path` | `datasets/arch_concepts` | images + same-named `.txt` captions (ch. 2) |
| `caption_ext` | `txt` | caption file extension |
| `caption_dropout_rate` | `0.05` | 5% of the time the caption is dropped, so the model also learns the unconditional path — this is what keeps CFG working at inference |
| `cache_latents_to_disk` | `true` | encode images once, reuse; big speed-up on long runs |
| `cache_text_embeddings` | `true` | encode captions once, reuse |
| `num_workers` / `prefetch_factor` / `pin_memory` | `4` / `4` / `true` | data-loader throughput; raise if the GPU waits for data |
| `is_reg` | `false` | this is not a regularization set (class images used to fight language drift) |
| `network_weight` | `1` | per-dataset adapter strength — the knob for weighting subsets (ch. 1) |
| `resolution` | `[1024]` | resolution buckets; a single bucket here |
| `num_repeats` | `1` | how many times each image appears per epoch |

Add more entries under `datasets:` to train several subsets with different weights.

## Train — the knobs that matter

| Parameter | Value | What it does |
|---|---|---|
| `batch_size` | `2` | images per step |
| `gradient_accumulation` | `2` | accumulate 2 micro-batches → effective batch 4 |
| `steps` | `3500` | total optimizer steps |
| `lr` | `0.00005` | learning rate (5e-5) — conservative; lower is slower but steadier |
| `lr_scheduler` | `cosine` | LR decays along a cosine curve |
| `optimizer` | `adamw` | full-precision AdamW (8-bit variants exist for small GPUs) |
| `weight_decay` | `0.0001` | mild regularization |
| `max_grad_norm` | `1.0` | gradient clipping — guards against spikes |
| `train_unet` / `train_text_encoder` | `true` / `false` | train the image model only; the text encoder stays frozen |
| `unload_text_encoder` | `true` | drop the TE from VRAM after its embeddings are cached |
| `gradient_checkpointing` | `true` | trade compute for memory |
| `noise_scheduler` | `flowmatch` | the flow-matching objective Krea 2 uses |
| `loss_type` | `mse` | standard squared-error loss |
| `dtype` | `bf16` | bfloat16 throughout |
| `ema_config` | `use_ema: true`, `decay 0.99` | keeps a smoothed copy of the weights — steadier samples, less jitter between checkpoints |

Three more sit in this block and are worth an A/B rather than a rule:

- `timestep_type: linear` — how training timesteps are sampled across the noise schedule.
- `content_or_style: content` — biases which part of that schedule gets emphasis. **This run used `content` even though the target is a style.** Check the ai-toolkit docs for your version and test `style` on a short run before assuming either is correct for your goal.
- `blank_prompt_preservation: false` — related to keeping the base model's empty-prompt behaviour intact; off here.

## Model & performance

| Parameter | Value | What it does |
|---|---|---|
| `name_or_path` | `krea/Krea-2-Raw` | the base model |
| `arch` | `krea2` | explicit architecture flag |
| `quantize` / `quantize_te` | `false` / `false` | no quantization — the 80 GB card holds full weights |
| `qtype` / `qtype_te` | `qfloat8` | **inert while `quantize` is false** — these only apply when you turn quantization on |
| `low_vram` | `false` | memory-saving mode, off |
| `layer_offloading` | `false` | offloading layers to CPU, off; the two `*_percent` values are inert with it |
| `compile` / `block_compile` | `true` / `true` | `torch.compile` speed-up; expect the first steps to be slow while it warms up |
| `compile_mode` / `compile_dynamic` / `compile_fullgraph` | `default` / `true` / `false` | compilation strategy; dynamic shapes help when resolution buckets vary |

## Sampling — your validation grid

This block is not decoration: it is how you choose a checkpoint.

| Parameter | Value | Why |
|---|---|---|
| `sample_every` | `250` | matches `save_every` — every checkpoint gets its own samples |
| `seed` / `walk_seed` | `42` / `false` | **fixed seed** — images are comparable across the whole run |
| `samples` | 5 prompts | drawn from the dataset vocabulary, each ending with the trigger |
| `width` / `height` | `1024` | training resolution |
| `guidance_scale` / `sample_steps` | `4` / `50` | Raw needs real CFG and a full step count |
| `skip_first_sample` | `true` | no step-0 sample; the base model's output is already known |

Lay the samples out as a strip — one prompt per row, checkpoints as columns — and pick the last checkpoint before the style starts to burn in.

## Save & logging

| Parameter | Value | What it does |
|---|---|---|
| `save_every` | `250` | checkpoint cadence |
| `max_step_saves_to_keep` | `16` | rolling limit; 14 saves fit, so nothing is deleted |
| `dtype` | `bf16` | checkpoint precision |
| `save_format` | `diffusers` | key naming of the saved adapter — **check your loader** (ch. 4); kohya-style keys are the other common option |
| `push_to_hub` | `false` | nothing is uploaded — keep it that way for third-party material |
| `log_every` / `use_ui_logger` | `10` / `true` | logging cadence and the ai-toolkit UI |
| `sqlite_db_path` | `./aitk_db.db` | the UI's local database |

## What to change for your own run

| Change | Where |
|---|---|
| Your dataset folder | `datasets[0].folder_path` |
| Your output folder | `training_folder` |
| Your trigger handling | keep `trigger_word: null` **if** captions already carry it; otherwise set it and remove it from captions |
| Run length | `steps` — recompute the epochs table above |
| Capacity | `linear` / `linear_alpha`, `lokr_factor` |
| Learning rate | `lr` — change one thing at a time |
| Validation prompts | `sample.samples` — use **your** vocabulary, keep the seed fixed |

## If you have 24 GB instead of 80

Not tested in this case study — a starting point to verify on your own card:

| Parameter | Try |
|---|---|
| `quantize` / `quantize_te` | `true` (the `qfloat8` values already sit there) |
| `low_vram` | `true` |
| `layer_offloading` | `true`, tune the two percentages |
| `batch_size` / `gradient_accumulation` | `1` / `4` — keeps the effective batch at 4 |
| `optimizer` | an 8-bit variant |
| `compile` | `false` if compilation misbehaves |

Everything else — caching, gradient checkpointing, frozen text encoder — is already memory-friendly.

## Checklist

- [ ] Epochs computed: steps × effective batch ÷ images
- [ ] Trigger appears exactly once per caption (config `trigger_word` matches that decision)
- [ ] `sample_every` = `save_every`, fixed seed, prompts from your vocabulary
- [ ] Output path is yours; `push_to_hub: false`
- [ ] Memory flags match your GPU (inert `qtype` values understood)
- [ ] Checkpoint chosen from the sample strip, not from the last save

Your dataset is ready and the run is configured. Next: loading the result and generating with it.

---

**Next:** [4 · Inference](04-inference.md) — the ComfyUI workflow, node by node.
