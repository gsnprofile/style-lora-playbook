# 4 · Inference

Generation happens in ComfyUI. But before you open it, build the prompt — from the captions themselves.

## Build the prompt from your captions

The LoRA speaks the vocabulary of its captions, so the strongest prompts are not invented from scratch — they are composed from that same vocabulary. Combine every caption into one file (`cat *.txt > all_captions.txt` in your dataset folder), load it into a strong text LLM — **Qwen4-Max**, for example — and ask it to write one caption for your subject using only the vocabulary and sentence patterns present in that file: describe only what is in the frame, never name the style, and end with `in style of YOUR_TOKEN`. 

What comes back is a prompt written in the LoRA's own language — paste it into the workflow. It works because the trigger and the repeated phrases are what the training bound to the style ([ch. 1](01-dataset-curation.md), [ch. 2](02-captioning.md)): a free-form prompt drifts, a vocabulary-built prompt lands. If the combined file exceeds your LLM's context, feed a representative sample instead — a few hundred captions already carry the vocabulary.

## The workflow

The complete workflow: [`ComfyUI_Workflow.json`](../case-study/Stylized_Houses_Concepts_LoRA/ComfyUI_Workflow.json)

- Load it in ComfyUI — drag the `.json` onto the canvas (or **Load**). Three custom node packs are required — noise control, RTX finishing and the self-refining sampler — see [workflow_custom_nodes](../case-study/Stylized_Houses_Concepts_LoRA/workflow_custom_nodes.md).
- It is built for **Krea 2 Raw** with noise injection, sized to run on a 24 GB card.
- Point the LoRA loader at your trained adapter, paste the prompt from the step above, and queue.

https://github.com/user-attachments/assets/a1f65949-342c-423b-a8e6-bb2097548ce1

## The breath test

The real check is not a subject from the dataset — it is a subject that was **never** in it.

Generate something absent from the training set. In this case study that is the **Orthodox chapel** in the [README](../README.md) header: a building type that does not appear in any of the ~1,600 captions. Prompt it with the method above and run it through the same workflow.

- The style carries over to the unseen subject → the LoRA learned the **essence** and breathes.
- It only reproduces training subjects → it memorized pixels ([ch. 1](01-dataset-curation.md)).

How easily the LoRA breathes is how you judge it: a LoRA that passes the breath test will follow your art direction to subjects you never showed it — which is exactly what production asks for.

## Checklist

- [ ] All captions combined into one file
- [ ] Prompt composed by the LLM from that vocabulary, ending with the trigger
- [ ] Workflow loads cleanly; missing nodes installed
- [ ] LoRA loader pointed at your trained adapter
- [ ] Breath test on an unseen subject passes
