#!/usr/bin/env python3
"""
Kids Letter Computer
=====================
A dead-simple, full-screen "computer" for a small child learning letters and
numbers. It shows nothing but big text on a colored background, written
left-to-right like normal reading/writing:

 - Every letter/number/operator key the child presses is echoed on screen
   immediately, left-aligned, growing to the right as they type.
 - Up to 3 lines are visible at a time (older lines scroll off the top).
 - Typing is always "live" - nothing is hidden while you type. A line is
   only locked into history (moving on to a fresh line) when Enter is
   pressed.
 - Letters default to CAPITALS. Pressing Shift toggles between capitals and
   lowercase (it's a toggle, not a hold-down-to-shift key).
 - The line being typed is scanned for simple math expressions (runs of
   digits/operators like "2+5") anywhere inside it, not just at the end.
   After a several-second pause with no typing (MATH_ANNOTATE_DELAY_SECONDS,
   default 5s - deliberately unhurried so a slow typist isn't interrupted
   mid-thought), any math found gets annotated with its answer. This is a
   pure display
   overlay - the underlying text you're editing never contains the "="
   part, so typing more always extends the *real* expression, and the next
   pause re-annotates with the updated answer.
   - If the line is (or ends with) exactly one math expression, it's shown
     merged with its answer, with any leading text split onto its own line
     above: "3+3" -> "3+3=6"; "askjfhadkfjhaf3+4" -> "askjfhadkfjhaf" /
     "3+4=7".
   - If there's math buried in the middle, more text after it, or more
     than one separate expression, the full original line is shown
     unchanged, with one answer line added underneath per expression
     found, in the order they appear - e.g.
     "lweihrlwkjehrliwjerlih3+3dkfghdkfjgh4+5sdgkj" becomes three lines:
     the original text, then "3+3=6", then "4+5=9". If there isn't room
     for all of them, only the most recent ones are shown (oldest matches
     scroll off first, same as any other line).
 - Typing certain fun Norwegian words (see emoji.py's TRIGGER_WORDS)
   instantly pops up a matching hand-drawn emoji animation. Typing a
   recognized first name or an ordinary everyday Norwegian word (see
   vocab.py's NAMES/WORDS) also sometimes pops up a random generic emoji -
   not every single time, so it stays a nice surprise rather than constant
   noise.
 - Pressing Enter commits the line and the whole text block does one quick,
   gentle "bounce" (down and back up) so a line break is always visible,
   even in the moment (right after a math pause) when the committed line
   lands in exactly the screen slot it was already in.
 - Pressing Enter twice in a row on an empty line clears the whole screen.
 - The background color slowly changes on a timer (not tied to input).
   Typing a Norwegian color word (e.g. "rød", "blå", "grønn" - see
   COLOR_WORDS) immediately sets the background to that exact color and
   holds it there for a full minute (or until a different color word is
   typed), before returning to the normal slow drift.
 - A quiet background game tracks whether the child types the Norwegian
   alphabet in order (A-Z, then Æ, Ø, Å), across all their typing - lines,
   math, emoji words, pauses, and all. A wrong letter resets progress, but
   mistakes can be corrected properly: type a wrong letter, erase it with
   Backspace, and type the right one, and progress is restored to right
   where it was - no need to start the whole alphabet over for a typo. A
   small "wow!" star encouragement fires every 5 correct letters (5, 10,
   15, 20, 25), and finishing all 29 triggers a big celebration (a flurry
   of stars/hearts/confetti plus a long, slow rainbow background sweep).
   See alphabet_game.py for details.

No mouse, no menus, no file access, nothing for a 4-year-old to break.

Designed to run full-screen directly on the Linux console (no desktop
environment needed), so it also works on older/slower Raspberry Pi boards
without needing a desktop environment or window manager installed. On the
target device (bokstavpi, an original Raspberry Pi 1 Model B+) this means
drawing straight to /dev/fb0 and reading the keyboard via evdev instead of
through SDL2's "kmsdrm" driver - see fb_backend.py and README.md for why
and how.
"""

import ast
import colorsys
import math
import operator
import os
import random
import re
import sys
import time

import pygame

import alphabet_game
import emoji
import fb_backend
from config import *  # noqa: F401,F403 - all tunable values; see config.py

# --------------------------------------------------------------------------
# Derived from config.py's OPERATOR_CHARS - not themselves config values,
# just the compiled form used at runtime.
# --------------------------------------------------------------------------

# Characters that can appear inside a math expression we try to evaluate
# (digits, the operators from config.OPERATOR_CHARS, a decimal point, and
# spaces).
MATH_CHARSET = set("0123456789" + OPERATOR_CHARS + ". ")

# Matches any maximal run of math-expression characters, wherever it occurs
# in a line (start, middle, or end) - e.g. in "abc3+4def5-2ghi" this finds
# "3+4" and "5-2" as separate candidate runs.
_MATH_RUN_RE = re.compile("[" + re.escape("".join(sorted(MATH_CHARSET))) + "]+")

# --------------------------------------------------------------------------
# Safe math evaluation (no eval()/exec() - only +, -, *, / on plain numbers)
# --------------------------------------------------------------------------

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _eval_node(node):
    if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
        return _SAFE_OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_eval_node(node.operand)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    raise ValueError("unsupported expression")


def compute_value(expr_text):
    """Try to evaluate `expr_text` as a simple arithmetic expression.
    Returns a formatted value string (e.g. "7", "3.5"), or None if it isn't
    valid math or contains no actual operator (a bare number like "5" is not
    treated as "math" - there would be nothing to annotate)."""
    stripped = expr_text.strip()
    if not stripped or not any(op in stripped for op in OPERATOR_CHARS):
        return None
    if not all(ch in MATH_CHARSET for ch in stripped):
        return None
    try:
        tree = ast.parse(stripped, mode="eval").body
        value = _eval_node(tree)
    except Exception:
        return None
    if isinstance(value, float):
        value = int(value) if value.is_integer() else round(value, 2)
    return str(value)


def find_math_matches(text):
    """Find every separate, valid math expression anywhere in `text` (not
    just at the end) - e.g. in "abc3+4def5-2ghi" this finds both "3+4" and
    "5-2", in that order. Returns a list of (start, end, expr, value_str)
    tuples, where start/end are the character offsets of the match within
    the original text (used to tell a trailing match from a buried one) and
    expr/value_str are the trimmed expression text and its computed answer.
    Runs that don't evaluate to a valid expression (e.g. an incomplete "3+")
    are skipped."""
    matches = []
    for m in _MATH_RUN_RE.finditer(text):
        candidate = m.group().strip()
        if not candidate:
            continue
        value = compute_value(candidate)
        if value is None:
            continue
        matches.append((m.start(), m.end(), candidate, value))
    return matches


def annotated_rows_for(text):
    """Turn a raw line of typed text into the row(s) it should be displayed
    as:

    - No math found anywhere -> the text unchanged, on its own row.
    - Exactly one math expression, and it runs all the way to the end of
      the line -> split into the leading text (if any) and the expression
      merged with its answer, e.g. "askjfhadkfjhaf3+4" -> "askjfhadkfjhaf" /
      "3+4=7", or just "3+3" -> "3+3=6" when there's no leading text.
    - Otherwise (math buried in the middle, text after it, or more than one
      separate expression found) -> the full original line unchanged, plus
      one answer row per expression found, in the order they appear. Only
      the most recent MAX_MATH_ANSWERS_SHOWN expressions get an answer row
      if there are more than that many.
    """
    matches = find_math_matches(text)
    if not matches:
        return [text]

    if len(matches) == 1:
        start, end, expr, value = matches[0]
        if end == len(text):
            prefix = text[:start].rstrip()
            math_row = f"{expr}={value}"
            return [prefix, math_row] if prefix else [math_row]

    answer_rows = [f"{expr}={value}" for (_, _, expr, value) in matches]
    answer_rows = answer_rows[-MAX_MATH_ANSWERS_SHOWN:]
    return [text] + answer_rows


# --------------------------------------------------------------------------
# App state
# --------------------------------------------------------------------------

class KidsComputer:
    def __init__(self, windowed=False):
        self.windowed = windowed
        self.fb_display = None   # set below in direct-framebuffer mode
        self.keyboard = None     # set below in direct-framebuffer mode
        os.environ.setdefault("SDL_NOMOUSE", "1")

        if windowed:
            # For testing on a laptop (e.g. macOS): a normal resizable
            # window instead of taking over the whole screen.
            pygame.init()
            pygame.mouse.set_visible(True)
            self.width, self.height = 800, 480
            self.screen = pygame.display.set_mode(
                (self.width, self.height), pygame.RESIZABLE
            )
            pygame.display.set_caption("Kids Letter Computer (TEST MODE)")
        else:
            # Production (bokstavpi): draw straight to /dev/fb0 and read the
            # keyboard via evdev, bypassing SDL2's "kmsdrm" video driver
            # entirely. On this specific hardware (Raspberry Pi 1 Model B+),
            # kmsdrm negotiates successfully at every DRM/KMS level - mode-
            # setting, framebuffer binding, even GPU-accelerated rendering
            # via kmscube - but never actually produces a visible picture on
            # the monitor, while the kernel's own boot splash/console text
            # (which goes through the plain pre-KMS /dev/fb0 device) always
            # does. See fb_backend.py's module docstring for the full story.
            os.environ["SDL_VIDEODRIVER"] = "dummy"
            pygame.init()
            self.fb_display = fb_backend.FramebufferDisplay()
            self.width, self.height = self.fb_display.width, self.fb_display.height
            self.screen = self.fb_display.new_surface()
            self.keyboard = fb_backend.EvdevKeyboard()

        self.font = self._load_font()
        self._text_cache = {}   # (text, color, max_width) -> rendered Surface; see _rendered_row()

        self.history = []       # committed lines, oldest first (raw text, undecorated)
        self.current_line = ""  # raw text of the line currently being typed

        self.caps_mode = True   # letters default to CAPITALS; Shift toggles this

        self.last_key_time = time.time()
        self.pending_empty_enter = False

        self.bg_from = random.choice(BACKGROUND_PALETTE)
        self.bg_to = random.choice(BACKGROUND_PALETTE)
        self.color_change_start = time.time()
        self.color_change_duration = random.uniform(COLOR_MIN_SECONDS, COLOR_MAX_SECONDS)

        self.esc_held_since = None

        self._enter_bounce_start = None  # set briefly when Enter commits a line

        self.emoji_manager = emoji.EmojiEffectManager()
        self.alphabet_game = alphabet_game.AlphabetGame()
        self.rainbow_sweep_until = None  # set to a future timestamp during celebration

        self.clock = pygame.time.Clock()
        self.running = True

    def _load_font(self):
        line_height = self.height // HISTORY_LINES
        size = int(line_height * 0.6)
        for path in FONT_CANDIDATES:
            if os.path.exists(path):
                return pygame.font.Font(path, size)
        return pygame.font.SysFont(None, size)

    # -- input handling ----------------------------------------------------

    def commit_current_line(self):
        """Lock the current line into history (raw text - annotation with a
        math answer, if any, is computed purely at display time) and start a
        fresh line."""
        if not self.current_line:
            return
        self.history.append(self.current_line)
        self.current_line = ""
        self.pending_empty_enter = False
        self._enter_bounce_start = time.time()

    def handle_enter(self):
        if self.current_line == "":
            if self.pending_empty_enter:
                # Enter-Enter on an empty line -> clear everything
                self.history = []
                self.current_line = ""
                self.pending_empty_enter = False
            else:
                self.pending_empty_enter = True
        else:
            self.commit_current_line()

    def handle_char(self, ch):
        self.pending_empty_enter = False
        self.current_line += ch

        # Instant word-completion check: does the line now end with a
        # recognized Norwegian trigger word (lol, glad, hjerte, ...)? If so,
        # fire its emoji reaction right away - no need to wait for a pause,
        # since finishing a whole word is itself an unambiguous signal.
        key = emoji.match_trigger(self.current_line)
        if key is not None:
            origin = self._current_line_end_position()
            self.emoji_manager.trigger(key, origin, self.width, self.height)

        # Color words: typing a whole, standalone color word (rød, blå, ...)
        # immediately re-targets the background to that exact color and
        # holds it there for COLOR_WORD_HOLD_SECONDS. This reuses the very
        # same bg_from/bg_to/color_change_start/color_change_duration state
        # the normal slow drift already uses (see update_background()), so
        # it gets the same smooth crossfade in, "holds" for the duration,
        # and then falls back into the normal random drift on its own -
        # no extra state or special-casing needed. Typing a *different*
        # color word before the hold expires just repeats this, switching
        # immediately to the new color.
        word = emoji.trailing_word(self.current_line)
        if word is not None:
            color = COLOR_WORDS.get(word)
            if color is not None:
                self.bg_from = self.bg_to
                self.bg_to = color
                self.color_change_start = time.time()
                self.color_change_duration = COLOR_WORD_HOLD_SECONDS

        # Alphabet game: every letter key (not digits/operators/space) feeds
        # the background "type the alphabet in order" tracker. This runs
        # across all typing, independent of lines/Enter/emoji words, so a
        # child can type the alphabet with pauses, math, or reactions mixed
        # in between without losing progress.
        if ch.isalpha():
            event = self.alphabet_game.handle_letter(ch)
            if event == "milestone":
                self.emoji_manager.trigger_milestone(self.width, self.height)
            elif event == "complete":
                self.emoji_manager.trigger_celebration(self.width, self.height)
                self.rainbow_sweep_until = time.time() + RAINBOW_SWEEP_SECONDS

    def _current_line_end_position(self):
        """Approximate (x, y) of the text cursor at the end of the line
        currently being typed, in screen coordinates - used as the launch
        point for the "zoom out of the word" emoji effect."""
        line_height = self.height // HISTORY_LINES
        left_x = int(self.width * LEFT_MARGIN_RATIO)
        rows = self.visible_rows()
        row_index = max(0, len(rows) - 1)
        total_height = line_height * len(rows) if rows else 0
        start_y = (self.height - total_height) // 2 if rows else 0
        y = start_y + row_index * line_height + line_height // 2
        text_width = self.font.size(self.current_line)[0] if self.current_line else 0
        x = min(left_x + text_width, self.width - 1)
        return (x, y)

    def handle_backspace(self):
        self.pending_empty_enter = False
        if not self.current_line:
            return
        erased_ch = self.current_line[-1]
        self.current_line = self.current_line[:-1]

        # Keep the alphabet game in sync with manual corrections: erasing a
        # letter undoes exactly the effect that letter had on the game (see
        # alphabet_game.AlphabetGame.handle_backspace), so "type a wrong
        # letter, erase it, type the right one" restores progress instead of
        # forcing a full restart. Erasing a digit/operator/space does
        # nothing here, since those never affected the game in the first
        # place.
        if erased_ch.isalpha():
            self.alphabet_game.handle_backspace()

    def toggle_caps(self):
        self.caps_mode = not self.caps_mode

    def process_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.VIDEORESIZE:
            self.width, self.height = event.w, event.h
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
            self.font = self._load_font()
            self._text_cache.clear()
            self.emoji_manager.handle_resize()
            return

        if event.type == pygame.KEYDOWN:
            self.last_key_time = time.time()

            if event.key == pygame.K_ESCAPE:
                if self.windowed:
                    # In test mode, quit immediately - no need for the
                    # hold-to-quit safeguard meant for the kid's kiosk.
                    self.running = False
                else:
                    self.esc_held_since = time.time()
                return

            if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                # Shift is a toggle here, not a hold-down modifier: press it
                # once to switch between CAPITALS (the default) and
                # lowercase. This is deliberately simpler than how Shift
                # works on a normal keyboard.
                self.toggle_caps()
                return

            if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                self.handle_enter()
                return

            if event.key == pygame.K_BACKSPACE:
                self.handle_backspace()
                return

            raw = event.unicode
            if not raw:
                return
            base = raw.lower()
            if base not in ALLOWED_CHARS:
                return
            # Case is controlled entirely by our own caps_mode toggle, not
            # by whatever the OS/keyboard thinks Shift is doing - so caps
            # lock is on by default without the child needing to hold
            # anything down.
            ch = raw.upper() if (raw.isalpha() and self.caps_mode) else \
                raw.lower() if raw.isalpha() else raw
            self.handle_char(ch)

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_ESCAPE:
                self.esc_held_since = None

    # -- background color ---------------------------------------------------

    def update_background(self):
        now = time.time()

        if self.rainbow_sweep_until is not None:
            remaining = self.rainbow_sweep_until - now
            if remaining <= 0:
                # Sweep finished - hand back off to the normal random drift,
                # starting fresh from whatever color the sweep ended on so
                # there's no visible jump.
                self.rainbow_sweep_until = None
                self.bg_from = self.bg_to
                self.color_change_start = now
                self.color_change_duration = random.uniform(COLOR_MIN_SECONDS, COLOR_MAX_SECONDS)
            else:
                elapsed = RAINBOW_SWEEP_SECONDS - remaining
                hue = (elapsed / RAINBOW_CYCLE_SECONDS) % 1.0
                r, g, b = colorsys.hsv_to_rgb(hue, 0.65, 1.0)
                color = (int(r * 255), int(g * 255), int(b * 255))
                # Keep bg_to in sync so a smooth handoff back to the normal
                # drift (above) picks up from here, not from a stale value.
                self.bg_to = color
                return color

        elapsed = now - self.color_change_start
        if elapsed >= self.color_change_duration:
            self.bg_from = self.bg_to
            self.bg_to = random.choice(BACKGROUND_PALETTE)
            self.color_change_start = now
            self.color_change_duration = random.uniform(COLOR_MIN_SECONDS, COLOR_MAX_SECONDS)
            elapsed = 0

        fade_t = min(1.0, elapsed / COLOR_FADE_SECONDS) if COLOR_FADE_SECONDS > 0 else 1.0
        return tuple(
            int(a + (b - a) * fade_t)
            for a, b in zip(self.bg_from, self.bg_to)
        )

    @staticmethod
    def text_color_for(bg):
        luminance = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
        return (20, 20, 20) if luminance > 150 else (255, 255, 255)

    def _enter_bounce_offset(self):
        """A small vertical offset (added to every row's y position) that
        eases from 0 down to a peak and back to 0 over ENTER_BOUNCE_SECONDS,
        right after Enter commits a line - a quick, visible "nod" so a line
        break is never silent. Returns 0 once the bounce has finished (and
        clears the state so we stop computing it every frame)."""
        if self._enter_bounce_start is None:
            return 0
        age = time.time() - self._enter_bounce_start
        if age >= ENTER_BOUNCE_SECONDS:
            self._enter_bounce_start = None
            return 0
        t = age / ENTER_BOUNCE_SECONDS
        line_height = self.height // HISTORY_LINES
        amplitude = line_height * ENTER_BOUNCE_FRACTION
        return amplitude * math.sin(t * math.pi)

    # -- drawing --------------------------------------------------------------

    def visible_rows(self):
        """Build the list of display rows (already split/annotated for
        math) and return the last HISTORY_LINES of them.

        Committed history lines are always shown annotated (there's no more
        typing coming for them). The current, in-progress line is shown as
        raw live text while the child is actively typing, and only gets the
        "=answer" annotation (and possible prefix/math split) once they've
        paused for MATH_ANNOTATE_DELAY_SECONDS - so resuming typing always
        continues the real underlying expression, never the annotated text.
        """
        rows = []
        for line in self.history:
            rows.extend(annotated_rows_for(line))

        if self.current_line:
            idle = time.time() - self.last_key_time
            if idle >= MATH_ANNOTATE_DELAY_SECONDS:
                rows.extend(annotated_rows_for(self.current_line))
            else:
                rows.append(self.current_line)

        return rows[-HISTORY_LINES:]

    def _rendered_row(self, row_text, text_color, max_width):
        """Render (and cache) one row of text as a Surface, keyed on its
        exact text/color/width. On weak hardware (bokstavpi's Pi 1 B+),
        re-running antialiased font rendering - and, worse, a full
        smoothscale pass for an overlong line - 30 times a second for text
        that hasn't actually changed since the last frame was the single
        biggest performance cost in the whole app (most frames, nothing
        being typed changes at all). Caching means each distinct row of
        text is rendered exactly once, the moment it first appears, and
        every subsequent frame just blits that same Surface again."""
        key = (row_text, text_color, max_width)
        cached = self._text_cache.get(key)
        if cached is not None:
            return cached

        surface = self.font.render(row_text, True, text_color)
        if surface.get_width() > max_width:
            scale = max_width / surface.get_width()
            new_size = (int(surface.get_width() * scale), int(surface.get_height() * scale))
            surface = pygame.transform.smoothscale(surface, new_size)

        # Defensive cap - in practice a single typing session only ever
        # produces a few dozen distinct rows, but this avoids unbounded
        # growth if the app is left running for a very long time.
        if len(self._text_cache) > 500:
            self._text_cache.clear()
        self._text_cache[key] = surface
        return surface

    def draw(self, bg_color):
        self.screen.fill(bg_color)
        text_color = self.text_color_for(bg_color)

        rows = self.visible_rows()
        line_height = self.height // HISTORY_LINES
        left_x = int(self.width * LEFT_MARGIN_RATIO)
        max_width = self.width - 2 * left_x

        # Render only the rows we have, vertically centered as a group but
        # left-aligned horizontally (text grows to the right, like writing).
        total_height = line_height * len(rows) if rows else 0
        start_y = (self.height - total_height) // 2 if rows else 0
        bounce_offset = self._enter_bounce_offset()

        for i, row_text in enumerate(rows):
            surface = self._rendered_row(row_text, text_color, max_width)
            y = start_y + i * line_height + (line_height - surface.get_height()) // 2 + int(bounce_offset)
            self.screen.blit(surface, (left_x, y))

        self.emoji_manager.draw(self.screen)

        if self.fb_display is not None:
            self.fb_display.flip(self.screen)
        else:
            pygame.display.flip()

    # -- main loop ------------------------------------------------------------

    def run(self):
        while self.running:
            dt_ms = self.clock.tick(30)
            dt = dt_ms / 1000.0

            events = self.keyboard.poll() if self.keyboard is not None else pygame.event.get()
            for event in events:
                self.process_event(event)

            if self.esc_held_since is not None and \
                    (time.time() - self.esc_held_since) >= QUIT_HOLD_SECONDS:
                self.running = False

            # Note: there's no auto-commit-to-history on a pause anymore.
            # The current line stays live (editable) until Enter is
            # pressed; a pause only triggers the math "=answer" display
            # annotation (handled inside visible_rows()), so typing more
            # after a pause continues to extend the real underlying text.

            self.emoji_manager.update(dt)

            bg_color = self.update_background()
            self.draw(bg_color)

        if self.keyboard is not None:
            self.keyboard.close()
        if self.fb_display is not None:
            self.fb_display.close()
        pygame.quit()


def main():
    # --test / -t: run in a normal resizable window instead of taking over
    # the whole screen. Handy for trying it out on a laptop (macOS, etc.)
    # before deploying to the Pi, where it always runs fullscreen.
    windowed = "--test" in sys.argv or "-t" in sys.argv
    app = KidsComputer(windowed=windowed)
    try:
        app.run()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    main()
