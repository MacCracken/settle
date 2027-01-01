# settle

The settings of the AGNOS desktop in a window: the theme, the pointer, the wallpaper and the clock. Settle in, settle on.

![settle in a dark and in a light theme](docs/settle.png)

**There is no "Apply".** What you choose is on the desktop within a second, so the desktop itself is the preview, and what was there before
is one click away. **And it goes both ways:** change the theme with Ctrl+F3 or the file with an editor, and the window shows it.

| | With the mouse | With the keys |
|---|---|---|
| Theme | click one | Left and Right |
| Pointer: how the arrow looks | click one | Left and Right |
| Wallpaper | click a picture; a folder opens; "No picture" takes it away | Up and Down, Enter |
| Clock | until it says what the clock on your wall says | Enter or Space on a button |
| From one part to the next | | Tab, Shift+Tab |

All of it is in one text file, `~/.aethersafha/config.cyml`, on AGNOS `/.aethersafha/config.cyml`. settle changes one value in it and leaves
your comments and everything else as they are. A line that is wrong is named at the bottom of the window, and a click puts it right.

## On AGNOS

settle 0.2.0 goes with aethersafha 0.21.0. An older desktop calls the line for the pointer wrong, and takes the others.

Open the launcher (Ctrl+F2, or the mark in the corner) and type "settings". The package puts `share/settle.desktop` into
`/usr/share/applications`, which is how the launcher finds it.

## Elsewhere

It opens on Wayland too, through [cylander](https://github.com/MacCracken/cylander), and says that this is for another desktop: it writes the file, and
aethersafha will find it there.

## Build

```bash
cyrius deps && cyrius build src/main.cyr build/settle
cyrius build --agnos src/main.cyr build/settle-agnos
```

It is [dhancha](https://github.com/MacCracken/dhancha)'s widgets in a window of cylander's, and
[vinyasa](https://github.com/MacCracken/vinyasa) reads and writes the file, for the desktop as well.

## Checks

- `bash scripts/gates.sh`, about half a minute: 758 assertions. Keys and clicks go in, and the file, the texts and the pixels are looked
  at: in all four themes the accent is where the keys go and nowhere else, and the two arrows are the ones that the desktop has, each in
  the card with its name. Once more with the font that is always there, and against a desktop in a process of its own. Faults were put in
  on purpose, 33 for 0.1.0 and 44 for 0.2.0, and each made one fail.
- `python3 scripts/desktop-test.py`, half a minute: the real desktop on Linux in QEMU, with a USB mouse. The window has to be what
  it should be, pixel for pixel, and everything has to be there after the desktop was ended and started again.
- agnos has `scripts/harness/settle-test.py`: found by typing "settings", all four changed by keys, the machine turned off, and
  the file read off its disk.

**It has not been run on a machine of its own.**

[What is missing](docs/development/roadmap.md) · [Why it is a program of its own](docs/adr/001-a-program-of-its-own.md) · AGPL-3.0-only.
