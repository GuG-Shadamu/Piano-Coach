[中文](README.zh.md)

# PianoCoach

**Learn piano with falling notes and sheet music that wait for you.** Connect a digital piano, and PianoCoach shows which key to press with which finger, and moves on only when you get it right.

This is a casual, vibe-coded side project, and it borrows a lot from [Ivory](https://ivory-app.com/), including the look of the keyboard and the hills that show touch. For real practice, please use Ivory. PianoCoach is not affiliated with it.

![Playing a few bars of Canon in D: the page waits at a wrong key, then shows the result bar by bar](docs/demo.gif)

- **Waits for you.** Play at your own pace, or switch to keeping time with the beat.
- **Shows the fingers.** Left hand in blue, right hand in orange, finger numbers on the notes.
- **One hand at a time.** Choose left, right or both, any section, and a slower speed.
- **Checks long notes**, not just the first press. With the pedal shown, it also checks your pedalling when you keep time.
- **Touch (beta, off by default).** A hill rises above each key: the higher it is, the harder you struck. The dashed line shows how hard to play. Turn it on in Settings.
- **Sums up every run**: accuracy, time, trouble spots and what to try next.
- **Remembers the hard bars.** Every bar turns green or red, so you know what to practise next.
- **Works on an iPad.** The piano connects to the computer, and the iPad follows over your home network.
- **Bring your own music.** Import MusicXML, MXL or MIDI. Only have a photo or PDF? Copy the built-in instructions into an AI chat that reads images and paste its answer back. Five demo songs are included.
- **Runs on your computer.** No account. In English and Chinese.

![Practice screen with the pedal guide](docs/practice.jpg)

![Touch: the left hand played softer than the dashed line, the right hand a little harder](docs/touch.jpg)

![Song page](docs/songs.jpg)

## Use (Windows)

1. You need Python, and Chrome or Edge.
2. Download the zip from [Releases](https://github.com/GuG-Shadamu/Piano-Coach/releases) and unpack it. Or take the source code and, the first time, run `build-link.cmd`. It makes `piano-link.exe`, which talks to the piano.
3. Pair the digital piano in the Windows Bluetooth settings.
4. Double-click `start.cmd`. Keep the minimized Piano window open while you practise; the page itself can be closed.
5. For an iPad, press "Use an iPad" on the computer's page (it reads "Piano connected" once the piano is on). It shows the address to open. If Windows asks about the firewall, allow private networks, or the iPad cannot connect.

Imported songs and progress stay in the browser where you made them, so import on the iPad if you practise there. The music symbols come from Google Fonts; nothing about you or your songs is sent.

It has been used with one piano so far, a Roland NUVOLA-GX over Bluetooth.

## Files

- `index.html`: the whole page
- `serve.py`: serves the page on the computer and passes the keys on to the iPad
- `piano-link.cs`: receives the keys through Windows and can play notes on the piano
- `mic-draft.js`: draft for listening through the microphone, paused

Scores, recordings and the code in the iPad address are not in this repository. The page works without them and comes with five demo songs.

## License

[MIT](LICENSE)
