---
name: openverse-sfx
description: Find and download free real sound effects (whoosh, click, pop, page turn, ambience...) from Openverse, a library of over 5 million openly licensed audio files, with no account and no API key. Use when a video, animation, app or game needs a recorded sound, or when real-sfx has no library to pick from.
---

# Openverse sound effects

```
python3 scripts/openverse.py search "whoosh" --max-dur 3
python3 scripts/openverse.py get "whoosh" --n 5 --max-dur 3 --out ~/sfx/whoosh
```

- Only CC0 / public domain by default (no credit needed). `--license by` also allows CC BY: then the credit
  line in `credits.csv` must go with the published video. Never use `nc` or `nd` files.
- `get` writes the sounds plus `credits.csv` (title, author, licence, page) in the folder.
- Files are the preview MP3s from Freesound (about 128 kbps), good enough under a voice.
- The licence tag comes from the uploader. For a public video, open the page of each sound that is kept.
- Needs `api.openverse.org` and `cdn.freesound.org` allowed in a cloud session. Without a key the API
  allows 10 searches a day per IP, and a cloud session shares its IP with others, so it can be used up already.
  `get` searches too: go straight to `get` with good words, keep the files, and never loop. When it is used up,
  tell the user and make the sound with `earshot` meanwhile; do not work around the limit.
- You cannot hear: pick by title, tags and length, then check with `earshot` or `real-sfx`.

## With real-sfx
Put each kind in its own folder, then let real-sfx place them on the exact frame:

```
python3 ../real-sfx/scripts/setup.py add-library openverse ~/sfx --index
```
This writes the library path and an index into the `real-sfx` folder: do not commit those.
