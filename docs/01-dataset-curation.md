# 1 · Dataset Curation

> "Possibly the most important step in creation of your model starts with dataset curation."
> — Minta Carlson, Alvdansen Labs, [How I train a LoRA: m3lt style training overview](https://huggingface.co/blog/alvdansen/training-lora-m3lt)

Before a single training step runs, the dataset already decides most of the result. This chapter is about building a dataset that teaches a style — not a photocopier.

## The memorization trap

> A LoRA that perfectly reproduces its training images is a badly trained LoRA. It is a memorization device wearing a trained model's costume.

The goal of a dataset is to make the model **understand the essence of a style or a character**, not to copy pixels. If your LoRA can only redraw what it has seen, it has learned nothing useful — production work always asks for subjects, angles and situations that were never in the dataset.

The test is simple: ask the model for something absent from the dataset and see whether the style survives. The chapel in the [README](../README.md) header is exactly this test — an Orthodox chapel, a subject the training set never contained, rendered in the learned visual language.

## Frequency is importance

One mechanism governs everything in this chapter: **the frequency with which a word, phrase — or visual motif — appears across the dataset signals its importance.** Consistent repetition binds a term to the concept you are training; whatever is never named gets absorbed into the token instead.

That is why `in the style of CH1B3` appears in **every** caption — it becomes the handle you can invoke later. The inverse is just as important: **name once what you do not want repeated; repeat what you want to invoke.** A `red hat` mentioned only in the one image where it appears stays a controllable variable. A phrase present everywhere becomes part of the model's vocabulary.
[In the CH1B3 example](#in-the-ch1b3-example) below.

The same logic applies to images: a pose, a background or a subject that appears in every picture gets baked into the token. The rest of this chapter is essentially the management of frequency.

## Split the dataset into subsets

Do not build one giant pile. Split the dataset into **logical subsets** — for a character: pose A, pose B, pose C; for a style: subject families (interiors, exteriors, props, environments).

Why:

- The model stops overfitting to whatever pose or background happens to dominate.
- You can balance coverage without collecting a giant dataset.

You can control dataset subsets either with the `datasets` parameter in Ai-Toolkit or with a dedicated phrase-token in the captions — a recurring phrase that marks every caption of a subset, so the frequency principle above works per subset.

## Curate a board, not a pile

A dataset is an **art-directed reference board**, not a folder of "everything by one artist". Select for coherence:

- **One color family** — a shared palette across the set.
- **One composition language** — similar framing, scale relationships, level of detail.
- **One mood** — the images should feel like they belong to the same project.

Random images by the same artist can still teach conflicting things. Curate as if you were building a style guide for a team: every image should answer "yes, this is what our style looks like".

## Leave room for empty scenes

For a style LoRA, **10–15% of the dataset should contain no main subject at all**: empty interiors, landscapes, rooms without characters. This is what teaches the model that the style lives independently of the subject.

```text
an empty room with a window and a red light in the style of CH1B3
an empty room with a window and a wooden floor in the style of CH1B3
a drawing of a room with a potted plant in the style of CH1B3
```

Without these, the token fuses with "the thing that is always in the frame" — and the LoRA fails the chapel test.

## Captions are part of the dataset

Images teach the model what the style looks like. **Captions teach it what is *not* the style.** The model learns far more flexibly when it is told, image by image, where the background ends and the clothing begins. The principles below build on alvdansen's [key observations on effective captioning](https://huggingface.co/blog/alvdansen/enhancing-lora-training-through-effective-captions).

The rule: **everything that should not become part of the style or character must be explicitly named.**

### Name what must not become the style

Caption the variables — background, clothing, pose, lighting — precisely because you do *not* want them baked into the token:

```text
a woman sitting in front of a television watching a show in the style of CH1B3
a girl looking out the window at the sunset in the style of CH1B3
```

Name the elements that are not directly related to the concept you are training. What is named stays controllable; what is never named gets absorbed.

### Never name the style itself

Do **not** write `watercolor`, `anime`, `pixel art` or any other established style word. The base model already carries a huge, stubborn context for those words — your token would have to compete with it, and the unique aesthetic of your dataset gets diluted.

Use generic medium words instead — `drawing`, `painting`, `illustration` — and let the token absorb the actual style:

```text
a drawing of an old man with a beard in the style of CH1B3
a painting of a woman with red hair in a bubble in the style of CH1B3
an illustration of a woman with blonde hair and a pink shirt in the style of CH1B3
```

### Describe only what is in the frame

If it is a close-up, do not describe the shoes. Captions that invent off-frame content teach the model to hallucinate it later.

### Mix formats — carefully

A known robustness trick is to mix caption formats — roughly a third each:

```text
Narrative:  a portrait of a girl in a red hat and blue glasses in the style of CH1B3
List:       girl, red hat, blue glasses, portrait, in the style of CH1B3
Simple:     a girl in the style of CH1B3
```

The unique token goes into **every** format. But note: on modern architectures with T5-based text encoders (Krea 2 among them), **narrative captions work best**. Treat the mix as optional seasoning for robustness, not as the rule — narrative first.

### A working caption formula

```text
[Who / What] + [Doing what / Where] + [Clothing / background details] + in the style of [YOUR_TOKEN]
```

The formula is a starting point, not a closed checklist. What else is worth naming is **your call as an artist** — you know which aspects carry your style. The two points below are only examples of what you might find useful, not a required list:

- **Basic shape language.** Your shapes are bouba or kiki — rounded and soft, or spiky and sharp. The base model already carries implicit associations between form words and visuals (the bouba/kiki effect), so words like `rounded`, `chunky`, `angular`, `tapered` can give the training something to hold on to besides pixels.
- **Texture detail.** How worked-out the surfaces are — `clean flat shapes`, `rough brush texture` — is another aspect you can put into words.

If something else defines your style — line weight, lighting logic, palette behavior, level of abstraction — name it. There is no universal list: you decide what is worth capturing in your dataset.

## In the CH1B3 example

The case study dataset is ~1,600 stylized architecture concepts with a hand-designed caption vocabulary. The payoff of subject/style separation is visible in the [README](../README.md) header: an Orthodox chapel — a subject that never appeared in the dataset — still renders in the learned style.

Real caption examples from the case study (text only, no dataset images) live in [`Stylized_Houses_Concept_LoRA/Dataset_Captions`](../case-study/Stylized_Houses_Concepts_LoRA/Dataset_Captions.txt).

## Checklist

- [ ] The dataset reads as one art-directed board: shared palette, composition language, mood
- [ ] Split into logical subsets; no single pose or background dominates
- [ ] 10–15% of the set are empty scenes without the main subject
- [ ] The trigger phrase is in every caption
- [ ] Every variable (background, clothing, pose) is named where it appears
- [ ] No established style words (`watercolor`, `anime`, …); generic medium words instead
- [ ] Captions describe only what is in the frame
- [ ] Basic shape language and texture detail are named where useful
- [ ] Narrative-first captions; format mixing is optional

## Sources

- alvdansen — [How I train a LoRA: m3lt style training overview](https://huggingface.co/blog/alvdansen/training-lora-m3lt) (July 2024): dataset curation, subsets, aesthetic coherence.
- alvdansen — [Enhancing Image Model Dreambooth Training Through Effective Captioning](https://huggingface.co/blog/alvdansen/enhancing-lora-training-through-effective-captions) (June 2024): frequency, naming variables, format mixing, not naming the style.

---

**Next:** [2 · Captioning](02-captioning.md) — designing the controlled vocabulary and the trigger system in depth.
