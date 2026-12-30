#!/usr/bin/env python3
"""desktop-test.py — settle on the real desktop: a Linux guest in QEMU with aethersafha, and a USB mouse.

  python3 scripts/desktop-test.py            # needs ../aethersafha built for its QEMU harness, once:
                                             #   cd ../aethersafha && ./scripts/qemu-linux-input.sh focus

A theme, a picture and an hour are chosen with the mouse, the desktop is ended and started again. What is looked at is the
screen: settle's window is compared, pixel for pixel, with the picture that build/shot makes of the same settings, and
the desktop around it with what was chosen. Then the file. Exit 0 = passed, 1 = failed, 2 = could not run.
Everything is written under build/desktop.
"""
import gzip, importlib.util, os, re, shutil, socket, struct, subprocess, sys, tempfile, time, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AE = os.environ.get("AE_ROOT") or os.path.join(ROOT, "..", "aethersafha")
BIN = os.path.join(AE, "build/qemu-input")
OUT = os.path.join(ROOT, "build/desktop")
FONT = "usr/share/fonts/liberation/LiberationSans-Regular.ttf"
KERNEL = os.environ.get("AE_QEMU_KERNEL", "/boot/vmlinuz-linux")
OVMF = os.environ.get("AE_QEMU_OVMF", "/usr/share/edk2/x64/OVMF.4m.fd")
W, H = 620, 600
BEGIN = '# mine\ntheme = "mudra-dark"   # best\n'

for need in (KERNEL, OVMF, "/" + FONT, BIN + "/aethersafha", BIN + "/init", ROOT + "/build/settle", ROOT + "/build/shot"):
    if not os.path.exists(need):
        print("cannot run: there is no", need)
        sys.exit(2)
spec = importlib.util.spec_from_file_location("ae", os.path.join(AE, "scripts/qemu-input.py"))
ae = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ae)

shutil.rmtree(OUT, ignore_errors=True)
home = OUT + "/home"
os.makedirs(home + "/Pictures")
os.makedirs(home + "/.aethersafha")


def png(w, h, rgb):
    def part(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + part(b"IDAT", zlib.compress((b"\0" + bytes(rgb) * w) * h)) + part(b"IEND", b""))


TEAL, RUST = (20, 110, 120), (150, 70, 30)
for name, rgb in (("rust.png", RUST), ("teal.png", TEAL)):
    open(home + "/Pictures/" + name, "wb").write(png(320, 200, rgb))


def settings(text):
    open(home + "/.aethersafha/config.cyml", "w").write(text)


def shot(theme):
    """The picture of settle's window for the settings under `home`, and where its parts are."""
    path = OUT + "/want.ppm"
    r = subprocess.run([ROOT + "/build/shot", home, str(theme), str(W), str(H), path], capture_output=True, text=True, check=True)
    where = {}
    for line in r.stdout.splitlines():
        what, *v = line.split()
        where[what, int(v[0])] = [int(k) for k in v[1:]]
    return ae.read_ppm(path)[2], where


settings(BEGIN)
want, where = shot(0)
ents = [(d, 0o40755, None) for d in ("proc", "sys", "dev", "tmp", "usr", "usr/share", "usr/share/fonts", "usr/share/fonts/liberation",
                                     "Pictures", ".aethersafha")]
for name, path in (("init", BIN + "/init"), ("aethersafha", BIN + "/aethersafha"), ("settle", ROOT + "/build/settle")):
    ents.append((name, 0o100755, open(path, "rb").read()))
for name, path in ((FONT, "/" + FONT), ("Pictures/rust.png", home + "/Pictures/rust.png"), ("Pictures/teal.png", home + "/Pictures/teal.png"),
                   (".aethersafha/config.cyml", home + "/.aethersafha/config.cyml")):
    ents.append((name, 0o100644, open(path, "rb").read()))
with gzip.open(OUT + "/initramfs.gz", "wb", compresslevel=1) as f:
    f.write(ae.cpio_newc(ents))

serial, qmp_path, port_path = OUT + "/serial.log", tempfile.mktemp(prefix="settle-qmp."), tempfile.mktemp(prefix="settle-tty.")
qemu = subprocess.Popen([
    "qemu-system-x86_64", "-enable-kvm", "-m", "512", "-smp", "2", "-bios", OVMF, "-kernel", KERNEL, "-initrd", OUT + "/initramfs.gz",
    "-append", "console=tty0 console=ttyS0 rdinit=/init -- --settings-port --frames 0 --client /settle",
    "-vga", "std", "-display", "none", "-serial", "file:" + serial, "-serial", "unix:%s,server,nowait" % port_path,
    "-qmp", "unix:%s,server,nowait" % qmp_path, "-no-reboot", "-device", "qemu-xhci,id=xhci", "-device", "usb-mouse,bus=xhci.0"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

fails = []


def check(ok, what):
    print("  %s %s" % ("✅" if ok else "❌", what))
    if not ok:
        fails.append(what)


def log():
    return open(serial, errors="replace").read().replace("\r", "") if os.path.exists(serial) else ""


def wait(n, secs):
    """Until settle has shown its first frame for the n-th time."""
    t = time.time()
    while time.time() - t < secs:
        if log().count("setu client presented surface") >= n or qemu.poll() is not None:
            break
        time.sleep(0.1)
    return log().count("setu client presented surface") >= n


rc = 2
try:
    qmp = ae.QMP(qmp_path)
    if not wait(1, 40):
        print("cannot run: settle never showed a frame; see", serial)
        sys.exit(2)
    time.sleep(2)
    qmp.rel(ae.HOME, ae.HOME)
    time.sleep(1)
    n = 0

    def screen(name):
        global n
        n += 1
        path = "%s/%d-%s.ppm" % (OUT, n, name)
        qmp.dump(path)
        return ae.read_ppm(path)

    def px(img, x, y):
        k = 3 * (y * img[0] + x)
        return tuple(img[2][k:k + 3])

    def alike(img, want, ox, oy):
        """How many pixels of the window are as they should be, of a hundred. ⚠ The time may turn between the two."""
        same = 0
        for y in range(H):
            a = img[2][3 * ((oy + y) * img[0] + ox):3 * ((oy + y) * img[0] + ox + W)]
            b = want[3 * W * y:3 * W * (y + 1)]
            same += W if a == b else sum(a[k:k + 3] == b[k:k + 3] for k in range(0, 3 * W, 3))
        return 100.0 * same / (W * H)

    def click(what, i):
        x, y, w, h = where[what, i]
        for step, a in ((qmp.rel, (ox + x + w // 2, oy + y + h // 2)), (qmp.btn, (True,)), (qmp.btn, (False,)), (qmp.rel, (ae.HOME, ae.HOME))):
            step(*a)
            time.sleep(0.5)

    img = screen("start")
    # The window is found by the first row of its picture that goes through the four little desktops: the one above is another.
    top = where["card", 0][1] + 3
    row, above = want[3 * W * top:3 * W * (top + 1)], want[3 * W * (top - 1):3 * W * top]
    at = None
    k = img[2].find(row)
    while k >= 0 and at is None:
        if k % 3 == 0 and img[2][k - 3 * img[0]:k - 3 * img[0] + 3 * W] == above:
            at = k // 3
        k = img[2].find(row, k + 1)
    check(at is not None, "settle's window is on the screen")
    if at is None:
        raise SystemExit(1)
    ox, oy = at % img[0], at // img[0] - top
    check(alike(img, want, ox, oy) > 99.5, "  pixel for pixel the one that it should be (%.2f %%)" % alike(img, want, ox, oy))
    ground, panel = px(img, img[0] - 20, img[1] - 20), px(img, img[0] // 2, 3)

    click("card", 2)
    time.sleep(2.5)
    img = screen("theme")
    settings(BEGIN.replace("mudra-dark", "mudra-light"))
    want, where = shot(2)
    check(px(img, img[0] // 2, 3) != panel and px(img, img[0] - 20, img[1] - 20) != ground, "a click on Mudra light: the desktop is in it")
    check(alike(img, want, ox, oy) > 99.5, "  and the window too (%.2f %%)" % alike(img, want, ox, oy))

    rows = [i for (what, i) in where if what == "row"]
    click("row", rows[-1])                          # teal.png is the last one
    time.sleep(2.5)
    img = screen("picture")
    check(px(img, img[0] - 20, img[1] - 20) == TEAL, "a click on teal.png: it is the desktop's wallpaper")

    def panel_strip(img):
        return b"".join(img[2][3 * (y * img[0] + img[0] - 260):3 * (y * img[0] + img[0])] for y in range(26))
    clock = panel_strip(img)
    click("button", 1)
    time.sleep(2.5)
    img = screen("clock")
    check(panel_strip(img) != clock, "a click on \"+ 1 h\": the clock on the desktop's panel is another one")
    settings(BEGIN.replace("mudra-dark", "mudra-light") + 'wallpaper = "~/Pictures/teal.png"\nutc-offset = "+01:00"\n')
    want, where = shot(2)
    # The button has the keys now and the picture of `shot` has them on the themes, so what is above and beside them is compared.
    qmp.chord("ctrl", "f3")
    time.sleep(3)
    img = screen("ctrl-f3")
    x, y, w, h = where["card", 3]
    line = [px(img, ox + x + 1, oy + y + 1) == px(img, ox + x + 1, oy + y + h - 2)
            and px(img, ox + x + 1, oy + y + 1) != px(img, ox + 5, oy + 5)]
    check(all(line), "Ctrl+F3: the window has the bar on the next theme, for the desktop wrote it")
    qmp.chord("ctrl", "q")
    time.sleep(0.8)
    qmp.chord("ctrl", "q")
    again = wait(2, 30)
    time.sleep(2.5)
    check(again, "ended and started again")
    img = screen("again")
    check(px(img, img[0] - 20, img[1] - 20) == TEAL, "  the picture is there")
    end = BEGIN.replace("mudra-dark", "shanta-light") + 'wallpaper = "~/Pictures/teal.png"\nutc-offset = "+01:00"\n'
    # On AGNOS and here HOME is "/", where a path has no "~" to be written with.
    end = end.replace("~/", "/")
    settings(end.replace('"/', '"~/'))
    want, where = shot(3)
    check(alike(img, want, ox, oy) > 98, "  and settle has all of it (%.2f %%)" % alike(img, want, ox, oy))
    qmp.chord("ctrl", "q")
    time.sleep(0.8)
    qmp.chord("ctrl", "q")
    qemu.wait(timeout=20)
    kept = re.findall(r"  /\.aethersafha/config\.cyml = ((?:.*\n)*?)qemu_init:", log())
    check(len(kept) == 2 and kept[0] == kept[1] == end, "the file has the three of them, and the rest as it was: %r" % (kept[-1:],))
    rc = 1 if fails else 0
except SystemExit as e:
    rc = e.code
except (OSError, subprocess.TimeoutExpired) as e:
    print("cannot run:", e)
finally:
    if qemu.poll() is None:
        qemu.kill()
    for p in (qmp_path, port_path):
        if os.path.exists(p):
            os.unlink(p)
print({0: "PASS", 1: "FAIL", 2: "could not run"}[rc], "(screens in %s)" % OUT)
sys.exit(rc)
