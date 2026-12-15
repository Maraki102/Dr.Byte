# Thumbnail - session-4-free-trial-lie

**Idea:** 16:9 cover for "Dr. Byte's Session 4: The Free Trial Lie!" Viewer reaction: "I have one of those too".
**Target tool:** `scripts/thumbnail.py` (HTML/CSS, free, local). Character = `shorts/ref/dr-byte-reference.jpg`.

```
python scripts/thumbnail.py --text "Your *free trial* lied" --tag "SESSION 4" --sub "diagnosis: subscription amnesia" --layout right --out thumbnails/session-4-free-trial-lie.png
```

Variant B (A/B test):
```
python scripts/thumbnail.py --text "You *forgot* this" --tag "SESSION 4" --sub "your bank didn't" --layout right --out thumbnails/session-4-free-trial-lie-b.png
```

No background scene needed: the house navy + grid and the red eye carry it.

**Negative:** real app or bank logos, real prices, extra text beyond tag/text/sub, redrawn face.

**Settings:** 1920x1080 (default --scale 1.5), JPEG copy auto-written if PNG > 2 MB.

**Why:** Text sits in the left 55% (layout right = character on the right); 4 words, yellow on the lie.
"Session 4" tag builds the series; B tests a second-person curiosity gap against A's accusation.
