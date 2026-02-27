# Arena Picker ⚔️

A minimal character picker for games and casual match setups.

Designed for quick decisions — no friction, no setup.

---

## Demo

![Demo](docs/demo.gif)

---

## What it does

* Random character pick
* Character ban selection
* All-character battle setup
* Team splitting
* Flexible manual grouping

Works for fighting games, party games, or any character-based play.

---

## Concept

Simple UI.
Fast interaction.
Zero thinking overhead.

Pick characters. Start playing.

---

## Tech

* Python
* Streamlit
* PIL

---

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Notes

This repo ships with placeholder images under `assets/`.

To use your own images, put them in `assets_private/` (gitignored).  
The app prefers `assets/` when present, otherwise falls back to `assets_private/`.

To control display order, add `order.json` inside the active assets folder:
- `assets/order.json` or `assets_private/order.json` (a JSON array of filenames)

---
