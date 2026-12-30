[中文](README.zh.md)

# PianoCoach

A piano practice page. It shows a staff and falling notes, listens to the keys you play on a digital piano and tells you whether they are right. Use it on the computer or on an iPad on the same network. The interface is in English and Chinese; switch under Settings.

## Use (Windows)

1. You need Python, and Chrome or Edge.
2. The first time, run `build-link.cmd`. It makes `piano-link.exe`, which talks to the piano.
3. Pair the digital piano in the Windows Bluetooth settings.
4. Double-click `start.cmd`. Keep the minimized Piano window open while you practise; the page itself can be closed.
5. For an iPad, press "Use an iPad" on the computer's page. It shows the address to open.

It has been used with one piano so far, a Roland NUVOLA-GX over Bluetooth.

## Files

- `index.html`: the whole page
- `serve.py`: serves the page on the computer and passes the keys on to the iPad
- `piano-link.cs`: receives the keys through Windows and can play notes on the piano
- `mic-draft.js`: draft for listening through the microphone, paused

Scores, recordings and the code in the iPad address are not in this repository. The page works without them and comes with three demo songs.
