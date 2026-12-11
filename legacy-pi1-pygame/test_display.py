"""
Minimal kmsdrm/SDL2 diagnostic - NOT part of the app.

Fills the screen with cycling solid colors + big text for 30 seconds.
Writes every step to a plain log FILE on disk (not stdout/journal),
since StandardOutput=journal has mysteriously shown zero output from
this script in testing - writing to a file sidesteps that entirely.

Run it the SAME way the real service runs (via systemd, so it goes
through PAMName=login and gets DRM master) - see README troubleshooting
section for the systemctl override commands.
"""
import pygame
import time
import traceback

LOG_PATH = "/tmp/display_test.log"


def log(msg):
    with open(LOG_PATH, "a") as f:
        f.write(msg + "\n")
        f.flush()


# Start fresh each run
with open(LOG_PATH, "w") as f:
    f.write("")

log("script started")

try:
    pygame.init()
    log("pygame.init() ok")

    pygame.mouse.set_visible(False)
    log("mouse hidden")

    # Explicitly request 32-bit color depth. Known vc4-kms-v3d issue: the
    # firmware's own boot splash/console runs in 32-bit (RGB8888), but the
    # kernel driver sometimes switches the scanout buffer to 16-bit
    # (RGB565) once it takes over - if SDL2 then creates/writes a 32-bit
    # buffer against a 16-bit-configured plane, you get exactly this
    # symptom (mostly black, maybe a stray line) despite DRM reporting
    # success. Forcing depth=32 here tests that theory directly.
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN, depth=32)
    log("set_mode ok, screen size: %r, bitsize: %r" % (screen.get_size(), screen.get_bitsize()))
    log("video driver: %r" % (pygame.display.get_driver(),))
    info = pygame.display.Info()
    log("display Info: bitsize=%r bytesize=%r" % (info.bitsize, info.bytesize))

    try:
        font = pygame.font.SysFont(None, 200)
        log("font loaded ok")
    except Exception as e:
        log("font error: %r" % (e,))
        font = None

    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
    t0 = time.time()
    i = 0
    while time.time() - t0 < 30:
        c = colors[i % len(colors)]
        screen.fill(c)
        if font:
            text = font.render("TEST " + str(i), True, (0, 0, 0))
            screen.blit(text, (50, 50))
        pygame.display.flip()
        log("flip %d color %r" % (i, c))
        time.sleep(1)
        i += 1

    pygame.quit()
    log("done, pygame.quit() called")

except Exception:
    log("EXCEPTION:\n" + traceback.format_exc())
