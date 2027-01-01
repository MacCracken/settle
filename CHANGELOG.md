# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/), and versions follow [SemVer](https://semver.org/).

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
