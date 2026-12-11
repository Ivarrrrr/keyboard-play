"""
Direct Linux framebuffer (/dev/fb0) output + evdev keyboard input.

Why this exists: on bokstavpi (an original Raspberry Pi 1 Model B+, Rev
1.2), the modern vc4-kms-v3d/vc4-fkms-v3d DRM/KMS driver (used by SDL2's
"kmsdrm" video driver) negotiates successfully at every level - mode-
setting, framebuffer binding, even GPU-accelerated rendering confirmed via
`kmscube` - but never actually produces a visible picture on the monitor.
This was confirmed across every resolution, color depth, and both the
full-KMS and fake-KMS overlays; see the project memory / troubleshooting
history for the full diagnostic trail. The one thing that *does* reliably
show up on this exact hardware is the kernel's own boot splash and console
text, which both go through the plain, pre-KMS Linux framebuffer device
(/dev/fb0) - so this module bypasses SDL2/DRM entirely for drawing, and
writes pixels there directly, the same way those always-visible boot
messages do.

Keyboard input can no longer come from SDL2 either (it has no real window/
video backend left to attach input handling to), so this module also reads
the keyboard directly via evdev - the same approach already used elsewhere
in Ivar's Pi kiosk projects for input devices SDL's framebuffer backends
handle poorly (see photobooth-pi's mouse handling).

Usage from main.py:

    import fb_backend
    display = fb_backend.FramebufferDisplay()
    screen = display.new_surface()          # draw onto this like any Surface
    keyboard = fb_backend.EvdevKeyboard()
    ...
    for event in keyboard.poll():           # pygame-KEYDOWN/KEYUP-shaped
        process_event(event)
    ...
    display.flip(screen)                    # push the drawn frame to /dev/fb0
"""
import fcntl
import mmap
import os
import select

import pygame

# Linux console ioctl to stop the kernel's own text-console rendering (the
# blinking cursor, any stray text) from periodically overwriting whatever
# we've drawn into /dev/fb0 - the same mechanism DRM-based kiosk apps get
# "for free" when they take over a VT, except here we do it ourselves since
# we're not going through DRM at all. KD_TEXT restores normal console
# behavior on exit.
_KDSETMODE = 0x4B3A
_KD_TEXT = 0x00
_KD_GRAPHICS = 0x01

try:
    import evdev
    from evdev import ecodes
except ImportError:  # pragma: no cover - only hit if python3-evdev is missing
    evdev = None
    ecodes = None


class FramebufferDisplay:
    """Draws pygame Surfaces straight into /dev/fb0, converting to whatever
    pixel format the device actually reports (read from /sys/class/graphics/
    fb0/*, not assumed) instead of going through SDL2/DRM at all."""

    def __init__(self, fb_path="/dev/fb0", tty_path="/dev/tty1"):
        self.fb_path = fb_path
        self._tty_fd = self._enter_graphics_mode(tty_path)
        self.width, self.height = self._read_pair("virtual_size")
        self.bits_per_pixel = self._read_int("bits_per_pixel")
        try:
            self.stride = self._read_int("stride")
        except (FileNotFoundError, ValueError):
            self.stride = self.width * (self.bits_per_pixel // 8)

        if self.bits_per_pixel == 16:
            self._masks = (0xF800, 0x07E0, 0x001F, 0)          # RGB565
        elif self.bits_per_pixel == 32:
            self._masks = (0x00FF0000, 0x0000FF00, 0x000000FF, 0)  # XRGB8888
        else:
            raise RuntimeError(
                "fb_backend: unsupported framebuffer depth %d bpp "
                "(only 16 and 32 are handled)" % self.bits_per_pixel
            )

        self._fd = os.open(self.fb_path, os.O_RDWR)
        self._fb_size = self.stride * self.height
        self._mmap = mmap.mmap(
            self._fd, self._fb_size, mmap.MAP_SHARED,
            mmap.PROT_READ | mmap.PROT_WRITE,
        )

    @staticmethod
    def _enter_graphics_mode(tty_path):
        """Best-effort: tell the kernel console to stop drawing its own
        text/cursor onto this VT's framebuffer memory. If this fails (e.g.
        permissions, or tty_path isn't actually the foreground VT), drawing
        still works - it just risks visible cursor-blink corruption, so this
        is worth doing but not worth crashing over."""
        try:
            fd = os.open(tty_path, os.O_RDWR)
            fcntl.ioctl(fd, _KDSETMODE, _KD_GRAPHICS)
            return fd
        except OSError:
            return None

    @staticmethod
    def _read_sysfs(name):
        with open("/sys/class/graphics/fb0/%s" % name) as f:
            return f.read().strip()

    def _read_int(self, name):
        return int(self._read_sysfs(name))

    def _read_pair(self, name):
        a, b = self._read_sysfs(name).split(",")
        return int(a), int(b)

    def new_surface(self):
        """A Surface already in the framebuffer's own native pixel format
        (depth/masks) - the app draws into this directly. Doing it this way,
        rather than drawing to a generic 32-bit Surface and converting the
        *entire* screen on every flip(), is the difference between "usable"
        and "far too slow" on this CPU: individual blits (text, emoji
        sprites) still convert on the fly as needed, same as any pygame
        blit between differently-formatted surfaces, but that's a tiny
        fraction of the full-screen pixel count converted on every single
        frame."""
        return pygame.Surface(
            (self.width, self.height), depth=self.bits_per_pixel, masks=self._masks
        )

    def flip(self, surface):
        raw = surface.get_buffer().raw
        src_pitch = surface.get_pitch()
        bytes_per_pixel = self.bits_per_pixel // 8
        row_bytes = self.width * bytes_per_pixel

        if src_pitch == self.stride:
            self._mmap.seek(0)
            self._mmap.write(raw[: self.stride * self.height])
        else:
            for y in range(self.height):
                row = raw[y * src_pitch: y * src_pitch + row_bytes]
                self._mmap.seek(y * self.stride)
                self._mmap.write(row)

    def close(self):
        self._mmap.close()
        os.close(self._fd)
        if self._tty_fd is not None:
            try:
                fcntl.ioctl(self._tty_fd, _KDSETMODE, _KD_TEXT)
            except OSError:
                pass
            os.close(self._tty_fd)


class _FakeEvent:
    """Just enough of pygame's event interface for main.py's
    process_event() to consume unchanged (.type/.key/.unicode) - built from
    raw evdev key events instead of SDL's own event queue."""

    __slots__ = ("type", "key", "unicode")

    def __init__(self, type_, key=None, unicode=""):
        self.type = type_
        self.key = key
        self.unicode = unicode


def _build_key_table():
    """evdev keycode -> (pygame key constant, lowercase character or None).
    Character mapping assumes a Norwegian *physical* keyboard layout (the
    whole app is Norwegian) - the keys physically labelled Æ/Ø/Å are, on a
    standard Norwegian ISO layout, in the same physical positions as the US
    apostrophe/semicolon/left-bracket keys, which is what their evdev
    KEY_* names refer to (evdev codes are physical-position based, not
    layout-aware)."""
    table = {}
    for letter in "abcdefghijklmnopqrstuvwxyz":
        code = getattr(ecodes, "KEY_%s" % letter.upper())
        table[code] = (getattr(pygame, "K_%s" % letter), letter)
    for digit in "0123456789":
        code = getattr(ecodes, "KEY_%s" % digit)
        table[code] = (getattr(pygame, "K_%s" % digit), digit)
    table[ecodes.KEY_SPACE] = (pygame.K_SPACE, " ")
    table[ecodes.KEY_MINUS] = (pygame.K_MINUS, "-")
    table[ecodes.KEY_KPMINUS] = (pygame.K_KP_MINUS, "-")
    table[ecodes.KEY_KPPLUS] = (pygame.K_KP_PLUS, "+")
    table[ecodes.KEY_EQUAL] = (pygame.K_EQUALS, "+")
    table[ecodes.KEY_KPASTERISK] = (pygame.K_KP_MULTIPLY, "*")
    table[ecodes.KEY_SLASH] = (pygame.K_SLASH, "/")
    table[ecodes.KEY_KPSLASH] = (pygame.K_KP_DIVIDE, "/")
    # Norwegian physical layout: Æ/Ø/Å occupy the US apostrophe/semicolon/
    # left-bracket positions.
    table[ecodes.KEY_APOSTROPHE] = (pygame.K_QUOTE, "æ")
    table[ecodes.KEY_SEMICOLON] = (pygame.K_SEMICOLON, "ø")
    table[ecodes.KEY_LEFTBRACE] = (pygame.K_LEFTBRACKET, "å")
    return table


def _build_special_table():
    return {
        ecodes.KEY_ESC: pygame.K_ESCAPE,
        ecodes.KEY_LEFTSHIFT: pygame.K_LSHIFT,
        ecodes.KEY_RIGHTSHIFT: pygame.K_RSHIFT,
        ecodes.KEY_ENTER: pygame.K_RETURN,
        ecodes.KEY_KPENTER: pygame.K_KP_ENTER,
        ecodes.KEY_BACKSPACE: pygame.K_BACKSPACE,
    }


class EvdevKeyboard:
    """Polls every keyboard-capable evdev input device (there's often more
    than one /dev/input/eventX node for a single physical keyboard - e.g. a
    separate one for media keys) and turns raw key events into the
    pygame-KEYDOWN/KEYUP-shaped objects main.py's process_event() already
    knows how to handle."""

    def __init__(self):
        if evdev is None:
            raise RuntimeError(
                "python3-evdev is not installed - run: "
                "sudo apt install -y python3-evdev"
            )
        self._key_table = _build_key_table()
        self._special_table = _build_special_table()

        self.devices = []
        for path in evdev.list_devices():
            dev = evdev.InputDevice(path)
            caps = dev.capabilities().get(ecodes.EV_KEY, [])
            if ecodes.KEY_A in caps and ecodes.KEY_SPACE in caps:
                self.devices.append(dev)
        if not self.devices:
            raise RuntimeError(
                "fb_backend: no keyboard-like evdev device found under "
                "/dev/input/ - is a keyboard plugged in, and is bokstavpi "
                "in the 'input' group?"
            )
        self._fd_to_device = {dev.fd: dev for dev in self.devices}

    def poll(self):
        """Non-blocking: returns a list of fake events for every key press/
        release available right now (call once per frame)."""
        events = []
        ready, _, _ = select.select(list(self._fd_to_device.keys()), [], [], 0)
        for fd in ready:
            dev = self._fd_to_device[fd]
            try:
                pending = list(dev.read())
            except BlockingIOError:
                # Rare race: select() said ready, but another reader (or a
                # spurious wakeup) already drained it - nothing to do.
                continue
            for raw in pending:
                if raw.type != ecodes.EV_KEY or raw.value == 2:
                    # Not a key event, or a key-repeat - the app doesn't
                    # want OS-level auto-repeat (holding a key down isn't
                    # meant to spam characters here).
                    continue
                pg_type = pygame.KEYDOWN if raw.value == 1 else pygame.KEYUP
                if raw.code in self._special_table:
                    events.append(_FakeEvent(pg_type, key=self._special_table[raw.code]))
                elif raw.code in self._key_table:
                    pg_key, ch = self._key_table[raw.code]
                    events.append(_FakeEvent(
                        pg_type, key=pg_key,
                        unicode=ch if pg_type == pygame.KEYDOWN else "",
                    ))
        return events

    def close(self):
        for dev in self.devices:
            dev.close()
