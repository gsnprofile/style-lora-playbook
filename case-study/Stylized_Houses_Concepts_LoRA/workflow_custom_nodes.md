# Nodes used by this workflow

The workflow runs on ComfyUI's built-in nodes plus **three custom node packs**:

| Pack | What it does here |
|---|---|
| [ComfyUI_Noise](https://github.com/BlenderNeko/ComfyUI_Noise) | Noise control between samplers: `Get Sigma` computes how much noise a sampler expects at a given step, `Inject Noise` puts it back into the latent. This is the noise-injection part of the workflow. |
| [ComfyUI_Nvidia_VFX_Nodes](https://github.com/Comfy-Org/ComfyUI_Nvidia_VFX_Nodes) | GPU-accelerated RTX finishing: `RTX Video Super Resolution` upscales, denoises or deblurs the generated image. |
| [ComfyUI-SelfRefiningSamplerPlus](https://github.com/Alex240z/ComfyUI-SelfRefiningSamplerPlus) | Self-refining sampler with per-step curves for substeps and perturb strength. Accepts any base `KSAMPLER` and auto-detects flow-matching models such as Krea 2. |

## Install

Easiest path: load the workflow, then **ComfyUI-Manager → Install Missing Custom Nodes** — it lists exactly what is missing.

Manual:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/BlenderNeko/ComfyUI_Noise
git clone https://github.com/Comfy-Org/ComfyUI_Nvidia_VFX_Nodes
git clone https://github.com/Alex240z/ComfyUI-SelfRefiningSamplerPlus

# the VFX pack needs its Python dependency, installed with the SAME interpreter that runs ComfyUI
cd ComfyUI_Nvidia_VFX_Nodes
python -m pip install -r requirements.txt
```

Restart ComfyUI afterwards.

## Requirements for the VFX pack

- NVIDIA RTX GPU — CPU and non-NVIDIA GPUs are not supported
- CUDA-enabled PyTorch, **cu130 or newer**
- the `nvidia-vfx` Python package (installed by `requirements.txt`)
- RTX Video Frame Generation requires 40-series or later

## Pinning your versions

To record the exact commits you ran:

```bash
cd ComfyUI/custom_nodes
for d in ComfyUI_Noise ComfyUI_Nvidia_VFX_Nodes ComfyUI-SelfRefiningSamplerPlus; do
  echo "$d $(git -C "$d" rev-parse --short HEAD)"
done
```
