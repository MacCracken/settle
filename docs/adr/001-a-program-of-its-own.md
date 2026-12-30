# 1. A program of its own, which writes a file

2026-12-29. Accepted.

## Context

The theme was a key, the wallpaper and the clock's offset a line in a file. The operator asked for one place to change them by mouse.

## Decision

- **A program, and no part of the compositor.** It is started from the launcher like the others, and if it hangs the desktop does not.
- **It writes the settings file and tells nobody.** The desktop looks at that file once a second anyway. So there is no message in setu
  for it, no permission for who may send one, and whoever prefers an editor has the same thing.
- **At once, without "Apply".** The desktop is the preview. A picture is taken with Enter or a click and not as the bar passes over it,
  because the desktop reads the whole of it.
- **The clock is set by what it says, and not by a number or a city.** People know what time it is. A list of cities would promise that
  the clock changes by itself in spring, which it does not without the rules for that.
- **A program's own settings stay that program's.** abacus has its theme in abacus.

## Consequences

- A second goes by between a click and the desktop. This window is in the new theme at once.
- What the command line of the desktop says (`--wallpaper`, `--utc-offset`) stands over the file, and settle does not know of it.
- A setting comes to vinyasa first, then to the desktop, then here.
