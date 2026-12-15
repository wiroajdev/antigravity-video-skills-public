---
name: yt-package
description: Write and lint the title and thumbnail for a YouTube video as one pairing, checking truncation (desktop 60 / mobile 40 chars), duplication between title and thumbnail text, and vagueness before publish (Thai & English). Use for "title ideas", "what should I call this", "thumbnail text", "my CTR is bad", packaging, or Thai queries like "ตั้งชื่อคลิป YouTube", "คิดข้อความหน้าปก", "เช็กชื่อคลิปกับปก", "CTR ต่ำ".
---

# yt-package

The title and the thumbnail are **ONE unit**. Writing them separately is why most packaging fails: the thumbnail repeats the title, and half the click surface says the same thing twice.

```powershell
python "C:\Users\wiroa\.gemini\config\skills\yt-package\scripts\title.py" --title "..." --thumb "3 WORDS MAX"
python "C:\Users\wiroa\.gemini\config\skills\yt-package\scripts\title.py" titles.txt            # one per line, ranked
```

## Before you write

1. Check `C:\Users\wiroa\.gemini\config\shared\channel_voice.md` if it exists and is filled in (optional—do not block if empty).
2. Never invent a number, a result, or a source. If a concrete figure would strengthen the title and you do not have one, ask the user or write the line without it.

## Rules the tool enforces, and why

- **60 characters** is where desktop search truncates; **40 characters** is a mobile home feed. Both are reported because they fail differently: a desktop cut loses the tail, a mobile cut can lose the subject.
- **The thumbnail must not repeat the title.** Different words, same promise.
- **Three words / short phrase maximum on the thumbnail.** At mobile feed size, a long sentence becomes unreadable clutter.
- **A concrete number, name, or date** beats vague hype adjectives (`สุดยอด`, `อึ้ง`, `insane`, `crazy`, `ultimate`).
- **Two ALL-CAPS English words** is the ceiling before a title reads as spam.

## Write ten, keep three

1. Generate **10 title candidates** tailored to the video concept (matching the user's language—Thai or English).
2. Run all 10 through `scripts/title.py` (with the candidate thumbnail text via `--thumb`).
3. Present the **Top 3** with their scores, truncation preview, and any remaining issues.
4. For the winner, write a **Thumbnail Brief**:
   - Facial expression / focal subject
   - Framing & composition
   - Short thumbnail text (max 3–4 words / concise Thai phrase that complements, never duplicates, the title)
   - Background contrast notes so it pops at mobile feed size.

## The Gate

Nothing here publishes anything to YouTube. This skill writes and lints; the user decides and publishes.

End every run with:
- **Thai:** พร้อมเอาคู่ชื่อคลิป+หน้าปกนี้ไปใช้เลยไหม หรืออยากปรับมุมไหนเพิ่มครับ?
- **English:** Ship it, or change it?
