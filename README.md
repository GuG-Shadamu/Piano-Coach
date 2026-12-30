[中文](README.zh.md)

# PianoCoach

I'm learning piano and wanted something that waits for me when I get stuck, so I vibe-coded this. The notes fall, it shows which key and which finger, and it doesn't move until I press the right one.

A lot of it is borrowed from [Ivory](https://ivory-app.com/), like the look of the keyboard and the little hills that show how hard you play. If you want to practise seriously, go use Ivory. This is just a hobby project and has nothing to do with them.

![Playing a few bars of Canon in D](docs/demo.gif)

Once you know a piece, you can stop the waiting and play along with the beat instead. You can also practise one hand, loop a few bars or slow it down. Left hand is blue, right hand is orange. Bars you keep getting wrong turn red, so you can see where to go back to.

![Practice screen with the pedal guide](docs/practice.jpg)

The hills are still a beta, so they're off until you turn them on in Settings. A taller hill means you hit the key harder, and the dashed line is roughly how hard it should be.

![Touch hills, with the left hand played softer than suggested](docs/touch.jpg)

It comes with five demo songs. You can import your own as MusicXML, MXL or MIDI. If all you have is a photo or a PDF, the import page has a prompt you can paste into an AI chat along with the picture, and you paste the answer back. Check the result, since it can misread notes.

![Song page](docs/songs.jpg)

## Running it

Windows only. You need Python, Chrome or Edge, and a digital piano with Bluetooth. I've only tried it with my own piano, a Roland NUVOLA-GX.

1. Download the zip from [Releases](https://github.com/GuG-Shadamu/Piano-Coach/releases) and unpack it.
2. Pair the piano in Windows Bluetooth settings.
3. Double-click `start.cmd`. A small Piano window stays minimized; leave it open while you play.

If you cloned the source instead, run `build-link.cmd` once first. It builds `piano-link.exe`, the part that talks to the piano.

To read from an iPad, click "Use an iPad" on the computer (it says "Piano connected" when the piano is on) and open the address it gives you. If Windows asks about the firewall, allow private networks or the iPad won't get through.

Songs you import and your progress are saved in that browser only, so if you practise on the iPad, import there. There's no account. The page loads its music symbols from Google Fonts, but your songs aren't sent anywhere.

## Code

The whole page is `index.html`. `serve.py` serves it and passes the key presses to the iPad, and `piano-link.cs` gets them from the piano. `mic-draft.js` is an unfinished try at listening through a microphone.

[MIT license](LICENSE)
