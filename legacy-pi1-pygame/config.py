"""
Central configuration for Kids Letter Computer
=================================================
Every tunable number, duration, color, and threshold used by the app lives
in this one file, so you never have to go hunting through main.py / emoji.py
/ alphabet_game.py to tweak behavior - change a value here, copy the file to
the Pi, restart, done.

This module has zero dependencies (no pygame, no other project files), so
it's always safe to import first from anywhere. The other files pull
everything in with `from config import *`, so every name below is used
under its own name in main.py/emoji.py/alphabet_game.py exactly as before -
nothing about *how* the app behaves changed by this file existing, only
*where* the knobs live.

Word lists (emoji.py's TRIGGER_WORDS, vocab.py's NAMES/WORDS) are
deliberately **not** here - they're content tables tightly bound to the
code that uses them (TRIGGER_WORDS maps to drawing functions in emoji.py;
NAMES/WORDS have their own loader in vocab.py, including the extra_words.txt
drop-in mechanism), so they stay in those files. Everything else - every
plain number, color, and on/off threshold - is here.
"""

# --------------------------------------------------------------------------
# main.py - layout, timing, math, colors
# --------------------------------------------------------------------------

HISTORY_LINES = 3          # how many lines are visible on screen at once

# How long to wait, with no typing, before annotating a trailing math
# expression on the current line with its answer (e.g. "3+3" -> "3+3=6").
# This is purely a *display* overlay - the underlying text being edited
# never contains the "=" part, so resuming typing continues to extend the
# original expression ("3+3" + "+2" -> "3+3+2", not "3+3=6+2").
MATH_ANNOTATE_DELAY_SECONDS = 5.0

# How far from the left edge of the screen text starts, as a fraction of
# screen width. Text is left-aligned and grows to the right, like normal
# writing.
LEFT_MARGIN_RATIO = 0.05

# Background color changes on its own, every COLOR_MIN..COLOR_MAX seconds.
COLOR_MIN_SECONDS = 15
COLOR_MAX_SECONDS = 20
COLOR_FADE_SECONDS = 1.2   # smooth crossfade duration between colors

# When the alphabet game is completed, the background sweeps through
# rainbow colors as part of the celebration, before returning to the normal
# random-color drift. RAINBOW_SWEEP_SECONDS is the *total* length of the
# celebration; RAINBOW_CYCLE_SECONDS is how long a single full trip around
# the color wheel takes, so the sweep visibly cycles through the rainbow
# several times over its total duration rather than crawling through just
# one slow pass.
RAINBOW_SWEEP_SECONDS = 20.0
RAINBOW_CYCLE_SECONDS = 3.0

# When Enter commits a line, the whole text block does one quick, gentle
# "nod" (down and back up) so a line break is clearly visible even though a
# committed line often renders in the exact same screen slot the live line
# was already occupying.
ENTER_BOUNCE_SECONDS = 0.3
ENTER_BOUNCE_FRACTION = 0.12   # peak offset, as a fraction of one line's height

# Typing one of these Norwegian color words sets the background to that
# exact color for COLOR_WORD_HOLD_SECONDS (or until a *different* color word
# is typed, which immediately switches again) before returning to the
# normal slow random drift. Matched the same way as emoji trigger words -
# a whole, standalone word, case-insensitive. Add more colors here the same
# way - key is the lowercase Norwegian word, value is an (R, G, B) tuple.
COLOR_WORD_HOLD_SECONDS = 60.0
COLOR_WORDS = {
    "rød": (229, 57, 53),
    "blå": (33, 150, 243),
    "lyseblå": (100, 181, 246),
    "mørkeblå": (13, 71, 161),
    "grønn": (67, 160, 71),
    "lysegrønn": (139, 195, 74),
    "gul": (253, 216, 53),
    "oransje": (255, 152, 0),
    "lilla": (156, 39, 176),
    "fiolett": (156, 39, 176),
    "rosa": (244, 143, 177),
    "turkis": (0, 172, 193),
    "brun": (121, 85, 72),
    "svart": (40, 40, 40),
    "hvit": (250, 250, 250),
    "grå": (158, 158, 158),
}

# A friendly, high-contrast palette (not too dark, not neon-harsh) the
# background randomly drifts between.
BACKGROUND_PALETTE = [
    (255, 209, 102),  # warm yellow
    (6, 214, 160),    # mint green
    (17, 138, 178),   # ocean blue
    (239, 71, 111),   # coral pink
    (7, 59, 76),      # deep teal
    (255, 159, 28),   # orange
    (131, 56, 236),   # violet
    (58, 134, 255),   # sky blue
    (56, 176, 0),     # grass green
    (255, 89, 94),    # tomato red
]

# Only these characters can ever be typed/shown (checked against the
# lowercase form; actual displayed case is controlled by caps_mode, not by
# the OS's idea of Shift/CapsLock). Everything else (function keys, ctrl,
# alt, tab, etc.) is silently ignored - nothing for a kid to accidentally
# use to escape the app.
ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyzæøå0123456789+-*/ ")

# Hold ESC for this many seconds to quit (maintenance / parents only).
QUIT_HOLD_SECONDS = 3.0

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]

# Which characters count as math operators (used to both detect and
# evaluate math expressions found in a line).
OPERATOR_CHARS = "+-*/"

# When a line contains several separate math expressions, we only ever show
# answer lines for the most recent ones found (so 3 visible lines is always
# enough: the original line + its last 2 answers).
MAX_MATH_ANSWERS_SHOWN = 2

# --------------------------------------------------------------------------
# emoji.py - animation timing and generic-reaction frequency
# --------------------------------------------------------------------------

# Resolution of the "master" drawing for each emoji before any scaling.
BASE_EMOJI_PX = 240

# How many discrete pre-scaled sizes to generate per emoji per screen size.
SCALE_STEPS = 10

# -- "zoom from the word" effect --
ZOOM_DURATION_SECONDS = 1.3
ZOOM_FADE_START_FRACTION = 0.65   # starts fading out at 65% through the zoom
ZOOM_MAX_SIZE_FRACTION = 0.95     # grows to 95% of the shorter screen dimension
ZOOM_MIN_SIZE_PX = 40

# -- "rise from the bottom" effect (Teams-reaction style) --
RISE_DURATION_SECONDS = 2.6
RISE_BUBBLE_COUNT = 6
RISE_BUBBLE_SIZE_FRACTION = 0.11  # each bubble's size, as a fraction of the
                                   # shorter screen dimension
RISE_FADE_START_FRACTION = 0.7    # bubbles start fading in the last 30% of
                                   # their trip upward
RISE_HORIZONTAL_DRIFT_PX = 18      # small side-to-side wobble while rising

# Only let this many effects run at once - each one is cheap, but capping
# keeps things visually calm for a young child even if they type fast.
MAX_ACTIVE_EFFECTS = 2

# -- generic reactions for names and ordinary words --
# TRIGGER_WORDS in emoji.py (specific, hand-picked word -> emoji mappings)
# always fire. Names (vocab.NAMES) and ordinary Norwegian words (vocab.WORDS)
# that aren't one of those specific words fire a *random* generic emoji (see
# GENERIC_EXCLUDE_KEYS below) this fraction of the time: 1.0 = always fire,
# 0.0 = never. Set below 1.0 if a long typing session feels like too much
# constant animation.
NAME_FIRE_CHANCE = 1.0
WORD_FIRE_CHANCE = 1.0

# Which emoji keys are *excluded* from the random generic reaction pool
# (everything in emoji.EMOJI_DRAWERS except these is eligible). The sad
# face is excluded by default since it wouldn't make sense as a surprise
# reaction to someone's own name or an unrelated everyday word.
GENERIC_EXCLUDE_KEYS = ("sad",)

# -- alphabet-game celebration --
# When the child finishes typing the whole alphabet in order, we throw a
# bigger party than a normal word trigger: several star/heart effects at
# once, layered together. This deliberately bypasses MAX_ACTIVE_EFFECTS
# since it's a rare, special, and brief moment.
CELEBRATION_KEYS = ("star", "heart", "star", "party", "heart", "star")

# --------------------------------------------------------------------------
# alphabet_game.py
# --------------------------------------------------------------------------

# The Norwegian alphabet, in order. Æ, Ø, Å come after Z, per the standard
# Norwegian alphabet ordering. (Change this if you want to adapt the game
# to a different language's alphabet.)
NORWEGIAN_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ"

# Fire an in-progress "wow/star" encouragement after each of these many
# correct letters in a row (checked each time progress advances).
MILESTONE_LETTER_COUNTS = (5, 10, 15, 20, 25)

# How many past letter-keystrokes we remember for Backspace to undo. Capped
# (rather than unbounded) so a child mashing letters for a very long time
# without ever pressing Enter can't slowly grow memory usage forever.
MAX_UNDO_HISTORY = 500
