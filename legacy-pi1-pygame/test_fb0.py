"""
Minimal direct-framebuffer diagnostic - NOT part of the app.

Writes raw color bytes straight into /dev/fb0 via mmap, bypassing
SDL2/pygame/DRM entirely. This is the exact mechanism the kernel's own boot
splash and console text use on bokstavpi (proven to work visually), so if
this script also shows color, we know a direct-framebuffer rewrite of the
real app will work on this hardware. Logs every step to a file (not
stdout/journal - see test_display.py's header for why).

Run via the same systemd override technique as test_display.py (so it has
the right permissions via the video group - it does NOT need DRM master/
PAMName=login at all, since it never touches DRM).
"""
import mmap
import os
import time
import traceback

LOG_PATH = "/tmp/display_test.log"


def log(msg):
    with open(LOG_PATH, "a") as f:
        f.write(msg + "\n")
        f.flush()


with open(LOG_PATH, "w") as f:
    f.write("")

log("fb0 test started")

try:
    def read_sysfs(name):
        with open("/sys/class/graphics/fb0/%s" % name) as f:
            return f.read().strip()

    width, height = (int(x) for x in read_sysfs("virtual_size").split(","))
    bpp = int(read_sysfs("bits_per_pixel"))
    try:
        stride = int(read_sysfs("stride"))
    except FileNotFoundError:
        stride = width * (bpp // 8)

    log("fb0 info: width=%d height=%d bpp=%d stride=%d" % (width, height, bpp, stride))

    bytes_per_pixel = bpp // 8
    fb_size = stride * height

    fd = os.open("/dev/fb0", os.O_RDWR)
    mm = mmap.mmap(fd, fb_size, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE)
    log("mmap ok, size=%d" % fb_size)

    def pixel_bytes(r, g, b):
        if bpp == 16:
            # RGB565, little-endian
            value = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
            return value.to_bytes(2, "little")
        elif bpp == 32:
            # XRGB8888, little-endian in memory -> bytes are B, G, R, X
            return bytes((b, g, r, 0))
        else:
            raise RuntimeError("unsupported bpp %d" % bpp)

    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
    names = ["RED", "GREEN", "BLUE", "YELLOW"]
    row_bytes = width * bytes_per_pixel

    t0 = time.time()
    i = 0
    while time.time() - t0 < 30:
        r, g, b = colors[i % len(colors)]
        row = pixel_bytes(r, g, b) * width
        for y in range(height):
            mm.seek(y * stride)
            mm.write(row[:row_bytes])
        log("filled %s (%d,%d,%d)" % (names[i % len(colors)], r, g, b))
        time.sleep(1)
        i += 1

    mm.close()
    os.close(fd)
    log("done")

except Exception:
    log("EXCEPTION:\n" + traceback.format_exc())
