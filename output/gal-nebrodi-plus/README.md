# Video «GAL Nebrodi Plus»

Video informativo animato (4K, 30 fps, ~1:51) sulla storia e le attività del GAL Nebrodi Plus.
Design system ricavato dalla skill `ui-ux-pro-max` (verde natura #15803D, accento ambra #D97706, Outfit / Work Sans).

## Rigenerare

```bash
cd studio
npm i gsap@3 lucide-static          # icone e motore di animazione
# font Outfit/Work Sans in studio/fonts/, mappa in studio/sicily.json (da openpolis/geojson-italy)
python3 build.py                    # src.html -> index.html (inline icone, font, mappa)
python3 audio.py ../music.wav       # colonna sonora originale sintetizzata
node render.cjs 0 3330 out.mp4 30 png   # rendering fotogramma per fotogramma (Playwright + ffmpeg)
```

`index.html` espone `renderAt(t)`: ogni fotogramma è deterministico (timeline GSAP in pausa + `seek`).
