# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [SemVer](https://semver.org/).

## [0.2.0] - 2027-01-01

⛔ **It belongs with aethersafha 0.21.0.** The desktop up to 0.20.0 does not know the line that settle 0.2.0 writes for the pointer. It says in a
notice "There is no setting "pointer"" until the line is gone or the desktop is newer, and takes everything else in the file as before. Before a
pointer is chosen there is no such line.

### Added
- **Pointer:** the two arrows that the desktop's pointer can have, "Arrow" and "Mark", which is drawn after the mark of AGNOS. Both are shown twice
  as large as they are, in the colours that the desktop has them in. Chosen with a click or with Left and Right, and written at once as
  `pointer = "arrow"` or `pointer = "mark"`. A change from outside shows within a second, and a wrong line is named and put right, as with the
  theme. The text cursor, the hand and the arrows for an edge are the same with both

### Changed
- The window opens at 620 x 700, and its least size is 520 x 580: 100 and 140 pixels higher, for the new part. The least window shows four lines
  of the pictures, where it showed not quite three
- From the themes Tab goes to the pointers, and from there to the pictures
- vinyasa 0.1.0 → 0.2.0
- `scripts/desktop-test.py` chooses a pointer too where the desktop is aethersafha 0.21.0 or later, and looks for it on the screen. With any
  desktop it holds the two arrows in the window against the desktop's own

### Fixed
- **The keys on a theme that there is none of:** with a wrong line no theme is chosen, and nothing in the window showed that the keys go to the
  themes. Now the first one has an edge in the accent, as a button has: it is the one that Left and Right choose. The same with the pointer

## [0.1.1] - 2026-12-31

### Changed
- setu 0.12.0 → 0.13.0 and cylander 0.3.0 → 0.4.1

### Fixed
- On AGNOS the window keeps its content while it is resized. It could be empty for a frame at any step of a dragged edge
- Settle tells aethersafha that it is done when it ends, so that it is not taken for a crash on Linux either

## [0.1.0] - 2026-12-29

The settings of the AGNOS desktop in a window.

### Added
- **Theme:** the four of rupa as small desktops in their own colours. Chosen as the bar moves, and on this window at once.
- **Wallpaper:** the folders and the PNG and JPEG files in them, from the folder of the picture that is in use, or `~/Pictures`. The one in
  use has a mark. A file that is no picture, or larger than the desktop takes (16 MB), is refused with a word on why.
- **Clock:** the time and the date as the desktop shows them, and an hour or a quarter of an hour on or back, as far as any place is
  from UTC. "UTC" takes the offset away.
- A change from outside shows within a second. A wrong line in the file is named, and a choice puts it right.
- `share/settle.desktop`, for the desktop's launcher.
- Linux on x86_64 and aarch64, and AGNOS.
