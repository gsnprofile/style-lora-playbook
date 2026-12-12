# captioner.py [модель] [папка]
# пример: python captioner.py qwen3-vl:32b-instruct-q4_K_M ~/Houses_ConceptArt/
import base64, io, sys, time
from pathlib import Path
from PIL import Image
import ollama

try:
    from importlib.metadata import version
    print("ollama client:", version("ollama"))
except Exception:
    pass

MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen3-vl:32b-instruct-q4_K_M"
ROOT = Path(sys.argv[2] if len(sys.argv) > 2 else ".").expanduser()
MAX_SIDE = 1024          # исходники 2048: 1024 хватает и на вывески; можно 1536
TOKEN = "CH1B3"

PROMPT_TEMPLATE = """Ты составляешь капшены для датасета обучения LoRA. Пиши капшен НА АНГЛИЙСКОМ.

На изображении всегда архитектурный концепт дома/строения одной студии.
Не пиши об этом в капшене: стиль и принадлежность несёт токен.

Составь капшен только по тому, что видно в кадре:
1. Объект и функция: что за строение (inn, academy, hotel, settlement, cottage...)
   и этажность/ярусы.
2. Архитектурный регион и стиль: например East Asian pagoda roofs, European
   fairytale brick Gothic, adobe desert architecture, Nordic timber house,
   post-apocalyptic scrap-built — выбери ближайшее и опиши чертами
   (форма крыш, окна, колонны, балконы).
3. Архитектурные элементы и объекты: башни, лестницы, дымоходы, арки; вывески
   и знаки (короткие надписи цитируй); сюжетные props (снеговик, флаги,
   прилавки, транспорт).
4. Окружение и композиция: сезон, биом, рельеф, растительность, время суток
   и свет; ракурс (three-quarter view / isometric from above / eye-level).
5. Настроение: 1-2 слова (cozy, desolate, festive...).
6. Превалирующие формы: rounded organic / angular vertical / horizontal squat...
7. Материалы и их цвет; износ: rust, cracks, soot, faded paint — или clean
   surfaces; детализация текстур.

ЗАПРЕЩЕНО в капшене:
- слова о стиле: painterly, stylized, concept art, digital painting,
  brushstrokes, watercolor, anime, render;
- описание невидимых сторон и интерьеров;
- упоминание нейтрального светлого фона;
- оценки качества (beautiful, masterpiece).

Примеры трёх форматов:
Повествовательный: "A two-story snow-covered cottage with a round wooden door stands among drifts, a small snowman by the porch, soft overcast light, cozy mood, in style of CH1B3"
Список: "snow-covered cottage, round wooden door, stone chimney, snowman, drifts, overcast light, cozy, in style of CH1B3"
Простой: "Snow-covered cottage with a snowman by the door, in style of CH1B3"

{FORMAT}"""

FORMATS = {
    0: 'Формат повествовательный: связный абзац 40-70 слов, заканчивается фразой "in style of CH1B3".',
    1: 'Формат список: перечисление черт через запятую, 15-30 пунктов, заканчивается "in style of CH1B3".',
    2: 'Формат простой: одно предложение 8-15 слов, заканчивается "in style of CH1B3".',
}
PATTERN = [0, 1, 0, 2, 0, 1, 0, 2, 0, 1]   # ~50/30/20, детерминированно

def load_b64(path):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    if max(w, h) > MAX_SIDE:
        k = MAX_SIDE / max(w, h)
        img = img.resize((int(w * k), int(h * k)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()

def ask(b64, prompt):
    msgs = [{"role": "user", "content": prompt, "images": [b64]}]
    try:
        r = ollama.chat(model=MODEL, think=False,
                        options={"temperature": 0.3, "num_predict": 260},
                        messages=msgs)
        raw = (r["message"].get("content") or "").strip()
        if raw:
            return raw
    except TypeError:
        pass                       # старый клиент без параметра think
    except Exception as e:
        print(f"  (быстрая попытка не удалась: {e})")
    r = ollama.chat(model=MODEL,
                    options={"temperature": 0.3, "num_predict": 1024},
                    messages=msgs)
    msg = r["message"]
    raw = (msg.get("content") or "").strip()
    if not raw:
        raw = (msg.get("thinking") or "").strip()
    if not raw:
        raise ValueError("пустой ответ модели")
    return raw

def clean_caption(raw):
    c = raw.strip().replace("```", "")
    for pre in ("Caption:", "caption:", "Капшен:", "Капшен "):
        if c.startswith(pre):
            c = c[len(pre):].strip()
    c = c.strip('"').strip("'").strip()
    c = " ".join(c.split())        # схлопнуть переводы строк и двойные пробелы
    if TOKEN not in c:
        c += " in style of " + TOKEN
    return c

imgs = sorted(p for p in ROOT.rglob("*")
              if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
print(f"Картинок: {len(imgs)}")

done = skipped = 0
fmt_count = {0: 0, 1: 0, 2: 0}
start = time.time()

for i, p in enumerate(imgs, 1):
    txt = p.with_suffix(".txt")
    if txt.exists() and TOKEN in txt.read_text(encoding="utf-8", errors="ignore"):
        skipped += 1
        continue
    fmt = PATTERN[i % len(PATTERN)]
    prompt = PROMPT_TEMPLATE.replace("{FORMAT}", FORMATS[fmt])
    try:
        t0 = time.time()
        caption = clean_caption(ask(load_b64(p), prompt))
    except Exception as e:
        print(f"[{i}/{len(imgs)}] ERROR {p.name}: {e}")
        continue
    if txt.exists():
        # в .txt уже что-то лежит (например, теги теггера) — отодвигаем, не теряем
        txt.rename(p.parent / (p.stem + ".tags.txt"))
    txt.write_text(caption, encoding="utf-8")
    done += 1
    fmt_count[fmt] += 1
    eta = (time.time() - start) / max(done, 1) * (len(imgs) - i) / 60
    print(f"[{i}/{len(imgs)}] fmt{fmt} {p.name} ({time.time()-t0:.1f}s, ETA {eta:.0f}m)")
    print(f"    {caption[:100]}")

print(f"\nГотово: капшенов {done}, пропущено {skipped}")
print("Форматы:", fmt_count)