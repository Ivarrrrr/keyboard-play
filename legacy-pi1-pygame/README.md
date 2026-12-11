> **Superseded.** This native pygame/Raspberry Pi 1 B+ version has been
> replaced by a web-app rewrite - see `../README.md` and `../web/`. It's
> kept here only as a historical record of the (very thoroughly diagnosed)
> `vc4-kms-v3d`/`vc4-fkms-v3d` DRM incompatibility on that specific board,
> and of the `/dev/fb0` + evdev workaround that was built to get around it,
> in case either is ever useful again. Nothing here needs to be run or
> maintained going forward.

# Kids Letter Computer (original pygame / Raspberry Pi 1 B+ version)

A tiny "computer" for a 4-year-old: keyboard + Raspberry Pi + monitor, nothing
else. It boots straight into a full-screen app that shows big letters/numbers
as they're typed, does simple arithmetic, and has no menus, mouse, desktop,
or way to accidentally break out into a file system.

```
HI
3+3+2=8
```

## How it behaves

- Typing any letter (A-Z, ÆØÅ) or digit shows it, big, **left-aligned**,
  growing to the right as you type - just like normal writing.
- Letters default to **CAPITALS**. Pressing **Shift toggles** between
  capitals and lowercase (it's a toggle, not a hold-down-to-shift key - press
  it once to switch, press again to switch back).
- Up to **3 lines** are visible at once; older lines scroll off the top.
- Typing is always "live" - a line stays editable, nothing is hidden or
  locked away while you type. A line only moves into history (starting a
  fresh one) when **Enter** is pressed.
- The line is scanned for simple math (`3+3`, `10-3`, `4*2`, `9/3`)
  **anywhere inside it**, not just at the end. After a **5-second pause**
  with no typing, any math found gets annotated with its answer - a pure
  *display* effect, the text you're actually editing never changes. So if
  you then type `+2` after `3+3` has been annotated as `3+3=6`, it extends
  the real text to `3+3+2`, not `3+3=6+2`; the next pause re-annotates as
  `3+3+2=8`.
  - If the line is (or ends with) exactly **one** math expression, it's
    shown merged with its answer, with any leading text split onto its own
    line above: `3+3` becomes `3+3=6`; `askjfhadkfjhaf3+4` becomes
    `ASKJFHADKFJHAF` / `3+4=7`.
  - If there's math buried in the middle, more text after it, or **more
    than one** separate expression in the line, the full original line is
    shown unchanged, with one extra line added underneath per expression
    found, in order. For example `lweihrlwkjehrliwjerlih3+3dkfghdkfjgh4+5sdgkj`
    becomes three lines:
    ```
    LWEIHRLWKJEHRLIWJERLIH3+3DKFGHDKFJGH4+5SDGKJ
    3+3=6
    4+5=9
    ```
    If a line has more separate expressions than fit, only the most recent
    ones get an answer line (same "oldest scrolls off first" rule as
    everything else).
- Pressing **Enter** commits the line into history, and the whole text
  block does one quick, gentle **bounce** (down and back up) so a line
  break is always clearly visible - even right after a math pause, when the
  committed line would otherwise land in exactly the same screen slot the
  live line was already sitting in and nothing would visibly change.
- Pressing **Enter twice in a row** while the current line is empty clears
  the whole screen and starts over.
- The background color slowly drifts to a new color from a friendly palette
  every 15-20 seconds, independent of what's typed. Typing a **Norwegian
  color word** (`RØD`, `BLÅ`, `GRØNN`, ...) immediately sets the background
  to that exact color and holds it there for **1 minute** (or until a
  *different* color word is typed, which switches right away), before
  returning to the normal drift. See "Color words" below for the full list.
- Only letters, digits, space, and `+ - * /` do anything, plus Enter,
  Backspace, and Shift (to toggle case). Every other key (Tab, Alt, Ctrl,
  function keys, etc.) is ignored - there's nothing on the keyboard that
  opens a menu, task switcher, or settings screen.
- Holding **Esc for 3 seconds** quits the app (for you, not for a 4-year-old
  to find by accident) and drops back to a login prompt.
- Typing certain **fun Norwegian words** (e.g. `LOL`, `GLAD`, `HJERTE`,
  `KATT`) instantly triggers a fun, hand-drawn emoji animation - either
  zooming out from the word until it fills the screen, or a handful of
  small emoji rising from the bottom of the screen and drifting off the top
  (chosen at random each time). Typing a **recognized first name** or an
  **ordinary everyday Norwegian word** also triggers a random generic emoji
  reaction (100% of the time by default - tunable in `config.py`). See
  "Emoji reactions" below for the full word list, the name/word lists, and
  how to add more.
- A quiet background **alphabet game** watches everything typed and tracks
  whether the child is working through the Norwegian alphabet in order
  (A-Z, then Æ, Ø, Å). See "Alphabet game" below for how it works.

## Emoji reactions

The Pi runs completely offline, with no internet access ever - so every
emoji is drawn from scratch with simple pygame shapes (circles, polygons,
arcs), not downloaded images or a color-emoji font. This keeps things fast
and completely consistent even on the oldest Pi models, and means there's
nothing to set up or download for this feature to work.

The moment the child finishes typing a recognized word - it fires instantly,
no pause needed - its emoji pops up with one of two animations, picked at
random:

- **Zoom**: the emoji appears right where the word was typed and grows
  until it fills most of the screen, then fades away.
- **Rise**: a small cluster of the emoji drift up from the bottom of the
  screen and fade out near the top, like a chat reaction burst (similar to
  Microsoft Teams message reactions).

A word only triggers when it's typed as a whole, standalone word - so
`GLAD` triggers the smiley, but typing on into `GLADERE` does not (and
doesn't re-trigger anything once it's no longer a recognized word on its
own). This makes the effect predictable: it always happens right as a full
word is completed, not partway through or repeatedly while continuing to
type.

### Current word list (`emoji.py` -> `TRIGGER_WORDS`)

| Norwegian word(s)                                        | Emoji           |
|------------------------------------------------------------|-----------------|
| `lol`, `haha`, `hihi`, `hehe`, `morsom`, `gøy`, `artig`, `vits`, `tøysete` | laughing face |
| `glad`, `kul`, `fornøyd`, `blid`, `happy`                  | smiley face     |
| `hjerte`, `elsker`, `kjærlighet`, `kyss`, `klem`, `glipp`  | heart           |
| `sol`, `solskinn`                                          | sun             |
| `stjerne`, `wow`, `kjempebra`, `flott`, `supert`, `fantastisk`, `awesome` | star |
| `trist`, `lei`, `sur`                                      | sad face        |
| `hurra`, `bursdag`, `fest`, `yes`, `juhu`, `jippi`, `feiring` | party confetti |
| `katt`, `kattepus`, `kissemis`                             | cat             |
| `hund`, `bikkje`, `vovvov`                                 | dog             |
| `kake`, `bløtkake`, `sjokoladekake`                        | cake            |
| `måne`, `natt`                                             | moon            |
| `regnbue`                                                  | rainbow         |
| `blomst`, `rose`, `tulipan`                                | flower          |
| `fisk`, `gullfisk`                                         | fish            |
| `musikk`, `sang`, `synge`, `dans`, `danse`                 | musical notes   |
| `ild`, `brann`                                             | fire            |
| `bra`, `flink`, `kjempeflink`, `topp`, `perfekt`           | thumbs up       |
| `ballong`                                                  | balloon         |
| `gave`, `julegave`, `bursdagsgave`, `pakke`                | gift box        |
| `rakett`, `astronaut`, `verdensrommet`                     | rocket          |
| `konge`, `dronning`, `prinsesse`, `prins`                  | crown           |
| `sommerfugl`                                               | butterfly       |

### Names and everyday words also get a reaction

Beyond that hand-picked list, two bigger lists in **`vocab.py`** also
trigger a reaction - a *random* emoji from the full set (except the sad
face), rather than one tied to a specific word:

- **`NAMES`** - a broad mix of first names: Norwegian, common
  Muslim/Arabic/Somali/Pakistani/Kurdish/Turkish names, English names, and
  other names common in a diverse neighborhood like Groruddalen. Typing
  your own name or a friend's gets a fun surprise.
- **`WORDS`** - everyday Norwegian words (animals, food, family, nature,
  feelings, common verbs/adjectives, numbers-as-words, days, months, and
  much more) - **~800 words** combining `vocab.py`'s built-in list with the
  included `extra_words.txt`. This is still **not** a full Norwegian
  dictionary - there's no internet access available in this project's
  sandbox to fetch a real ~50,000-word frequency list from, and no offline
  system dictionary was available to build it from either - so it's a
  large, hand-picked word list rather than truly "all" words.

Both `NAME_FIRE_CHANCE` and `WORD_FIRE_CHANCE` (in `config.py`) default to
**1.0 (100%)** - every recognized name or word fires a reaction, every
time, no randomness. (They used to be damped down to avoid constant
animation during a long typing session - turn them back down, e.g. to
`0.5`, if 100% ever feels like too much.)

**Want an even bigger word list?** No code changes needed - just add more
words to `extra_words.txt` (one per line, lowercase) or `vocab.py`'s own
`WORDS`/`NAMES`, and they're picked up automatically at startup. The
easiest way to get a truly complete Norwegian dictionary is on a Mac with
internet access (e.g. `brew install hunspell` plus a Norwegian Bokmål
dictionary, then export it to one word per line and paste it into
`extra_words.txt`) - this project's sandbox has no internet access to fetch
one itself.

### Adding more words or emoji

Everything lives in `emoji.py` (and `vocab.py` for names/words):

- To map a **new word to an existing emoji**, add a line to the
  `TRIGGER_WORDS` dictionary, e.g. `"kjempebra": "smiley"`.
- To add a **brand new emoji shape**, write a small `draw_xxx(surface, px)`
  function near the other `draw_*` functions (they just call `pygame.draw`
  shape functions using the `_pt()`/`_len()` helpers to stay resolution
  independent), register it in `EMOJI_DRAWERS`, then point one or more
  words at its key in `TRIGGER_WORDS`.
- To add more **names or everyday words**, add them directly to `NAMES` /
  `WORDS` in `vocab.py`, or drop an `extra_words.txt` file next to it (see
  above) - no code changes needed either way.

No other code needs to change - the matching, caching, and both animations
work automatically for any word/emoji you add.

## Color words

Typing one of these Norwegian color words (as a whole, standalone word)
immediately sets the background to that color and holds it there for
**1 minute**, or until a *different* color word is typed (which switches
right away) - then it returns to the normal slow color drift.

`RØD`, `BLÅ`, `LYSEBLÅ`, `MØRKEBLÅ`, `GRØNN`, `LYSEGRØNN`, `GUL`, `ORANSJE`,
`LILLA`, `FIOLETT`, `ROSA`, `TURKIS`, `BRUN`, `SVART`, `HVIT`, `GRÅ`

The full list (with their exact RGB values) is `COLOR_WORDS` at the top of
`main.py` - add more color names there the same way.

## Alphabet game

This runs quietly in the background the whole time the app is on - there's
no menu or mode to enter, it just watches every letter key the child
presses.

- It tracks progress through the **Norwegian alphabet, in order**: A, B, C,
  ... Z, Æ, Ø, Å (29 letters total).
- Progress is tracked across **everything typed**, not just one line -
  pressing Enter, typing digits or math, triggering an emoji word, or
  pausing doesn't reset or pause anything. Only typing the *wrong* next
  letter resets progress, back to zero. (As a small kindness: if the wrong
  key typed happens to be `A` itself, it's counted as the start of a brand
  new attempt rather than wasted, so a child who notices their own mistake
  can just keep going without doing anything special.)
- Mistakes can also be **corrected properly with Backspace**: type a wrong
  letter, erase it, type the right one, and progress is restored to exactly
  where it was before the mistake - it doesn't force starting the whole
  alphabet over for a single typo.
- A small **"wow!" star encouragement** fires every 5 correct letters (at
  the 5th, 10th, 15th, 20th, and 25th), keeping a long alphabet recitation
  engaging the whole way through, not just near the very end.
- Finishing all **29 letters correctly in a row** triggers a bigger
  **celebration**: a flurry of stars, hearts, and confetti layered together,
  plus the background sweeping through the rainbow repeatedly over a long,
  slow 20-second celebration before returning to its normal slow color
  drift. Progress then automatically resets to zero so the game can be
  played again.

The game logic itself lives entirely in `alphabet_game.py` and knows
nothing about pygame or drawing - `main.py` just asks it "was that letter
right?" after every keystroke and reacts to what comes back (a milestone
star via `emoji.py`'s `trigger_milestone()`, or the celebration via
`trigger_celebration()` plus starting the rainbow sweep). To change the
milestone checkpoints, edit `MILESTONE_LETTER_COUNTS` in `alphabet_game.py`;
to change what the celebration throws on screen, edit `CELEBRATION_KEYS` in
`emoji.py`.

## Why this design runs on old Raspberry Pis

The app is pygame drawing straight to the console - no browser, no desktop
environment, no X11/Wayland/window manager/Chromium, all of which are heavy
and sluggish on a Pi 1/Zero/2. Raspberry Pi OS **Lite** (no desktop) is
enough, which boots in a few seconds on old hardware and leaves more RAM
for the app.

**Driver note (important) - `bokstavpi` is a special case:** normally this
project would use SDL2's `kmsdrm` video driver (the modern no-desktop
option - the old SDL1.2 `fbcon` name doesn't exist any more, and neither
does a generic `fbdev` driver, despite how it sounds; only `x11`,
`wayland`, `KMSDRM`, `offscreen`, and `dummy` are compiled into current
Raspberry Pi OS's pygame/SDL2). `x11`/`wayland` need a full windowing
system, which defeats the point of a Lite/no-desktop kiosk, so `kmsdrm`
would normally be the answer.

**On `bokstavpi` specifically (an original Raspberry Pi 1 Model B+, Rev
1.2), `kmsdrm` doesn't work at all** - not because of a missing package or
permission (those are all fixable, see below), but because the DRM/KMS
pipeline, while reporting success at every single step (mode-setting,
framebuffer binding, even confirmed GPU-accelerated rendering via
`kmscube`), never actually produces a visible picture on the monitor. This
was confirmed exhaustively: across both the `vc4-kms-v3d` (full KMS) and
`vc4-fkms-v3d` (fake KMS) overlays, at the monitor's native resolution and
at a forced-down safe resolution, at both 16-bit and 32-bit color depth,
and with both pygame's own software rendering *and* `kmscube`'s real
OpenGL ES rendering - every single combination produced the exact same
black screen (occasionally a thin stray line), while the kernel's own boot
splash and console text - which go through the much older, pre-KMS Linux
framebuffer device `/dev/fb0` - always displayed correctly. This looks like
a genuine kernel/hardware interaction bug specific to this oldest Pi model
paired with current kernels' KMS stack, not a configuration mistake.

**The fix: `main.py` bypasses SDL2/DRM entirely in production.** It draws
straight into `/dev/fb0` (the same mechanism the always-working boot splash
uses) and reads the keyboard directly via `evdev`, instead of going through
pygame's display/event system at all - see `fb_backend.py` for the
implementation and its module docstring for the full story. This only
applies when running for real (not `--test` mode, which still uses a normal
pygame window on your Mac, unaffected). Two things this approach needs:

1. **The user in the `video`, `input`, and `tty` groups** - `video` for
   `/dev/fb0` itself, `input` for reading the keyboard via `/dev/input/*`,
   and `tty` so the app can put `/dev/tty1` into graphics mode (stops the
   kernel's own console cursor from blinking through the picture - see
   `fb_backend.py`).
2. **`python3-evdev` installed** (`sudo apt install -y python3-evdev`) -
   this is the library used to read the keyboard directly, replacing
   SDL2's input handling.

If you ever deploy this project to a *different*, better-supported Pi
(2/3/4/5), plain `kmsdrm` should work fine there with no changes beyond
switching `main.py`'s production path back to `pygame.display.set_mode(...,
pygame.FULLSCREEN)` - the direct-framebuffer approach here is specifically
a workaround for this one board's quirk, not the normal/recommended path
for this project in general.

## Try it on your Mac first

You don't need a Pi to try the app out. It's plain pygame, so it runs on
macOS as-is - only the systemd service file (kiosk auto-start) is
Pi-specific.

```bash
# One-time setup
python3 -m venv venv
source venv/bin/activate
pip install pygame

# Run in a normal, resizable window (not fullscreen takeover)
python3 main.py --test
```

In test mode:
- It opens in a regular window instead of going fullscreen, and you can
  resize it.
- Esc quits immediately (on the real Pi kiosk it instead requires a
  3-second hold, so a curious 4-year-old can't exit by bumping the key).
- Everything else - left-to-right typing, Shift-to-toggle-case, the 3-line
  history, the live math annotation after a 5s pause, Enter to commit a
  line (with its little bounce), Enter-Enter to clear, the background color
  drift and color words, the emoji reactions, and the alphabet game -
  behaves exactly like it will on the Pi.

Try typing `lol`, `glad`, or `hjerte` to see the emoji reactions in action,
your own name to see the generic reaction, `rød` or `blå` to change the
background color, or type the alphabet start-to-finish
(`abcdefghijklmnopqrstuvwxyzæøå`) to see the milestone stars and the full
celebration.

Once you're happy with the behavior (or after tweaking any of the constants
at the top of `main.py`), move on to deploying it to the Pi below. On the
Pi you just run `python3 main.py` (no `--test` flag) and it goes fullscreen.

## Setup

### 1. Flash the OS

Use **Raspberry Pi Imager** to flash **Raspberry Pi OS Lite (32-bit)** to an
SD card. 32-bit Lite has the broadest hardware support for old boards.

In the Imager's advanced options (gear icon / Ctrl+Shift+X) you can
pre-configure a hostname, username/password, and Wi-Fi so you never need to
attach a second keyboard to do initial setup - handy since the kid's keyboard
will become the only input device.

### 2. First boot & basic setup

SSH in (or use a temporary keyboard+monitor) and run:

```bash
sudo apt update
sudo apt install -y python3-pygame python3-pip python3-evdev fonts-dejavu-core
```

(`python3-evdev` is needed for direct keyboard reading on `bokstavpi` - see
the driver note above. Harmless to install even if you end up on a Pi where
the normal `kmsdrm` path works fine instead.)

By default the kiosk runs as a separate, dedicated low-privilege user
(`kidspi`) rather than your own login user - keeps the kiosk account
isolated from whatever account you SSH in as:

```bash
sudo adduser --disabled-password --gecos "" kidspi
sudo usermod -aG video,input,tty kidspi
```

> **This device (`bokstavpi`)** is dedicated entirely to this app, so
> instead of a separate `kidspi` account it just runs as the device's own
> login user, `bokstavpi` - one less account to manage. `kids-computer.service`
> in this project is already set up this way (`User=bokstavpi`). All you
> need here is to make sure that user can read the keyboard and draw to the
> screen - `video` (for `/dev/fb0`), `input` (for the keyboard via
> `evdev`), and `tty` (so it can put `/dev/tty1` into graphics mode) - see
> the driver note above:
> ```bash
> sudo usermod -aG video,input,tty bokstavpi
> ```
> (Skip the `adduser`/`kidspi` block above entirely if you're setting up
> `bokstavpi` this way. If you ever deploy to a *different* Pi where you'd
> rather keep the kiosk account separate from your login, use the `kidspi`
> approach instead and change `User=`/`Group=` back in
> `kids-computer.service`.)

### 3. Copy the app

Copy this whole folder's `main.py`, `fb_backend.py`, `emoji.py`,
`alphabet_game.py`, `vocab.py`, `config.py`, **and** `extra_words.txt` to
the Pi (all are required - `main.py` imports `fb_backend.py` for the
direct-framebuffer display/keyboard, plus `emoji.py`/`alphabet_game.py`,
which both pull their settings from `config.py`, and `emoji.py` imports
`vocab.py`, which loads `extra_words.txt` automatically if present).

From your Mac, in this folder:

```bash
scp -o StrictHostKeyChecking=no main.py fb_backend.py emoji.py alphabet_game.py vocab.py config.py extra_words.txt kids-computer.service \
  bokstavpi@bokstavpi.local:/tmp/
```

(`-o StrictHostKeyChecking=no` skips the "authenticity of host can't be
established" prompt - handy since re-flashing the SD card gives the Pi a
new SSH host key each time, which would otherwise trigger that prompt, or
even a scary "REMOTE HOST IDENTIFICATION HAS CHANGED" warning/refusal if an
old key for `bokstavpi.local` is still in your Mac's `~/.ssh/known_hosts`
from a previous image. If you'd rather fix that properly instead: `ssh-keygen
-R bokstavpi.local` removes the stale entry, then a normal `scp`/`ssh` will
just ask once and remember the new key.)

Then on the Pi:

```bash
sudo mkdir -p /opt/kids-computer
sudo cp /tmp/main.py /tmp/fb_backend.py /tmp/emoji.py /tmp/alphabet_game.py /tmp/vocab.py /tmp/config.py /tmp/extra_words.txt /opt/kids-computer/
sudo chown -R bokstavpi:bokstavpi /opt/kids-computer
```

(If you went with a separate `kidspi` account instead, copy to `/tmp/` the
same way, then `chown -R kidspi:kidspi /opt/kids-computer` instead.)

Quick manual test before wiring up auto-start (run this at a console, not
over SSH, since it draws to the real `/dev/fb0` and reads the real
keyboard):

```bash
sudo -u bokstavpi python3 /opt/kids-computer/main.py
```

If that fails with `RuntimeError: python3-evdev is not installed`, run
`sudo apt install -y python3-evdev` (see step 2 above). If it fails with
`fb_backend: no keyboard-like evdev device found`, double check the
keyboard is actually plugged in and `bokstavpi` is in the `input` group.
Unlike the old `kmsdrm` approach, this manual test over SSH/console *can*
fully validate the real thing - there's no DRM-master/login-session
requirement here to work around.

Hold Esc for 3 seconds to quit the test run.

### 4. Make it boot straight into the app (kiosk mode)

Copy the provided systemd unit and enable it in place of the normal login
prompt on the main console (tty1):

```bash
sudo cp /tmp/kids-computer.service /etc/systemd/system/
sudo systemctl disable getty@tty1.service
sudo systemctl enable kids-computer.service
```

Reboot, and the Pi should go straight from boot splash into the app, with no
login prompt or desktop ever appearing:

```bash
sudo reboot
```

**If the screen stays black, or the service keeps restarting**, check
`sudo systemctl status kids-computer` / `sudo journalctl -u kids-computer`
for the actual error (use `sudo` - plain `journalctl` can silently omit a
service's own stdout/stderr lines depending on the system's journal
permissions, which cost a lot of confused debugging the first time around):

- `RuntimeError: python3-evdev is not installed` or `fb_backend: no
  keyboard-like evdev device found` - see the manual-test troubleshooting
  in step 3 above.
- `fb_backend: unsupported framebuffer depth` - `/dev/fb0` is reporting
  something other than 16 or 32 bits per pixel; check
  `cat /sys/class/graphics/fb0/bits_per_pixel` and extend
  `FramebufferDisplay.__init__` in `fb_backend.py` if you hit a real 3rd
  case (unlikely on Pi hardware).
- Any other error - it's a plain Python/file problem (missing file, typo,
  etc.) - the same as any other Python traceback.

If the service shows **no errors at all** (`systemctl status` says `active
(running)`, journal is clean) but the screen is still black, double-check
nothing else is also writing to `/dev/tty1` or `/dev/fb0` - e.g. confirm
`getty@tty1.service` is actually disabled (`systemctl status
getty@tty1.service` should say `inactive`/`masked`, not `active`), since a
competing text console can corrupt or fight over the same framebuffer
memory this app is drawing into.

### 5. Silence boot noise (optional but recommended)

So the only thing a child ever sees is the app itself, not kernel boot text:

```bash
sudo raspi-config
```
Go to **System Options -> Boot / Auto Login** and make sure it's set to
console auto-login is **not** needed (the systemd unit replaces the login
prompt entirely) - just make sure "Splash screen" is enabled, and optionally
add `quiet loglevel=0 logo.nologo` to `/boot/cmdline.txt` (`/boot/firmware/cmdline.txt`
on newer OS images) to suppress boot text.

Also disable screen blanking / power saving so the monitor never goes dark
on its own by adding to `/boot/cmdline.txt`:

```
consoleblank=0
```

### 6. Done

Plug in keyboard + monitor + power. It boots straight to a colored screen
ready for typing - no login, no desktop, no way out except the hidden
hold-Esc-3-seconds shortcut.

## Tuning it

**Every tunable number, duration, color, and threshold lives in one file:
`config.py`.** You never need to go hunting through `main.py`/`emoji.py`/
`alphabet_game.py` to change how the app behaves - open `config.py`, change
a value, copy it to the Pi, restart. The other files pull everything in
with `from config import *`, so nothing about *how* the app behaves changed
by `config.py` existing, only *where* the knobs live.

What's in there, grouped the same way as the file itself:

- **Layout & math**: `HISTORY_LINES` (lines visible at once, default 3),
  `MATH_ANNOTATE_DELAY_SECONDS` (idle pause before a math answer appears,
  default 5s), `LEFT_MARGIN_RATIO`, `OPERATOR_CHARS`,
  `MAX_MATH_ANSWERS_SHOWN`.
- **Background color**: `COLOR_MIN_SECONDS` / `COLOR_MAX_SECONDS` / 
  `COLOR_FADE_SECONDS` (the normal slow drift), `BACKGROUND_PALETTE` (the
  colors it picks from), `COLOR_WORDS` / `COLOR_WORD_HOLD_SECONDS` (which
  Norwegian words force which exact color, and for how long - default 60s),
  `RAINBOW_SWEEP_SECONDS` / `RAINBOW_CYCLE_SECONDS` (the alphabet-completion
  celebration sweep).
- **Enter feedback**: `ENTER_BOUNCE_SECONDS` / `ENTER_BOUNCE_FRACTION` - how
  long and how big the little "nod" is when Enter commits a line.
- **Keyboard & quitting**: `ALLOWED_CHARS`, `FONT_CANDIDATES`,
  `QUIT_HOLD_SECONDS`.
- **Emoji animations**: `BASE_EMOJI_PX`, `SCALE_STEPS`, the `ZOOM_*` and
  `RISE_*` timing/size settings, `MAX_ACTIVE_EFFECTS`, `CELEBRATION_KEYS`
  (what the alphabet-completion celebration throws on screen).
- **Name/word reactions**: `NAME_FIRE_CHANCE` / `WORD_FIRE_CHANCE` - how
  often a recognized name/word (as opposed to a specific `TRIGGER_WORDS`
  entry, which always fires) actually triggers a reaction. Both default to
  **1.0 (100% - always fires)**; turn either down (e.g. `0.5`) if that ever
  feels like too much during a long typing session. `GENERIC_EXCLUDE_KEYS`
  controls which emoji are *excluded* from that random reaction pool.
- **Alphabet game**: `NORWEGIAN_ALPHABET`, `MILESTONE_LETTER_COUNTS` (which
  letter counts trigger a "wow!" star - default every 5th), `MAX_UNDO_HISTORY`.

Word-list *content* (as opposed to timing/frequency) stays in its own
files, since it's tightly bound to the code that uses it:
`TRIGGER_WORDS`/`EMOJI_DRAWERS` in `emoji.py`, and `NAMES`/`WORDS` in
`vocab.py` (or drop words into `extra_words.txt` - see "Names and everyday
words also get a reaction" above).

After editing, copy the updated file(s) to `/opt/kids-computer/` on the Pi
and run `sudo systemctl restart kids-computer`.
