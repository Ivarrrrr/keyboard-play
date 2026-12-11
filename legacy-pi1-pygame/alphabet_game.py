"""
Alphabet Game
==============
A quiet, always-running background game: it watches every letter the child
types and tracks whether they're working their way through the Norwegian
alphabet **in order** - A through Å, including Æ, Ø, Å (29 letters total).

Design notes:

 - Progress is tracked across everything typed since app start (or since
   the last full completion) - it is **not** tied to a single line. Pressing
   Enter, typing digits/math/spaces, or triggering an emoji word does not
   reset or pause progress; only typing the *wrong* next letter does. This
   matches how a 4-year-old actually plays: they might pause to admire an
   emoji, or an "=" answer pops up, and should be able to just keep going.
 - Only letter keys participate at all. Digits, operators, spaces, Enter,
   and Backspace are simply invisible to this game - they neither advance
   nor reset progress.
 - Matching is exact and strict: the next letter must be correct. A wrong
   letter resets progress back to the very start. As a small kindness, if
   the *mistaken* key happens to be "A" (the alphabet's first letter), it's
   counted as the start of a fresh attempt rather than being wasted - so a
   child who notices their own mistake can just start again immediately
   without needing to do anything special.
 - Mistakes can also be corrected properly with Backspace: typing a wrong
   letter, erasing it, and typing the right one restores progress to
   exactly where it was before the mistake - it does not force a full
   restart. This mirrors main.py's own text editing (Backspace just erases
   the last character), so "type wrong, erase, type right" behaves the way
   a child (or parent helping them) would expect. See handle_backspace().
 - Several "you're doing great!" encouragement moments fire along the way
   (see MILESTONE_LETTER_COUNTS below) to keep a full 29-letter recitation
   engaging rather than only rewarding the very end.
 - Reaching all 29 correct in a row fires a full celebration, and then
   resets back to zero so the game can be played again.

This module only tracks state and reports events - it has no idea about
pygame, drawing, or emoji. main.py is responsible for reacting to the
events this returns (e.g. by triggering a star or a celebration animation).
"""

import collections

from config import *  # noqa: F401,F403 - NORWEGIAN_ALPHABET, MILESTONE_LETTER_COUNTS,
                       # MAX_UNDO_HISTORY; see config.py


class AlphabetGame:
    """Tracks progress through the Norwegian alphabet typed in order.

    Call handle_letter(ch) once per letter character the child types (skip
    digits/operators/space/etc. - see module docstring). It returns one of:

      - "milestone" - the child just hit one of MILESTONE_LETTER_COUNTS;
        show a small "wow!" encouragement.
      - "complete"  - the child just finished the whole alphabet in order;
        show the big celebration. Progress is automatically reset to zero
        afterward so they can play again.
      - None        - nothing notable happened (either an ordinary correct
        letter with no milestone yet, or a wrong letter that silently reset
        progress - mistakes are never flagged, to keep things encouraging
        rather than punishing for a young child).

    Call handle_backspace() once whenever the child erases a letter
    character (main.py is responsible for only calling it for letters, not
    for erased digits/operators/spaces, which never affected this game in
    the first place). This undoes exactly the effect that letter's
    handle_letter() call had - whether that was advancing progress or
    resetting it after a mistake - so "type wrong, erase, type right"
    restores progress to right where it was before the mistake, rather than
    forcing a full restart.
    """

    def __init__(self):
        self.progress = 0
        self._milestones_fired = set()
        # One snapshot of (progress, milestones_fired) pushed before each
        # letter keystroke is processed, so handle_backspace() can restore
        # exactly the state that preceded it - this is what makes
        # "type wrong, erase, type right" work like real text editing
        # rather than forcing a full restart of the whole alphabet.
        self._undo_stack = collections.deque(maxlen=MAX_UNDO_HISTORY)

    def handle_letter(self, ch):
        ch = ch.upper()
        if ch not in NORWEGIAN_ALPHABET:
            return None

        self._undo_stack.append((self.progress, frozenset(self._milestones_fired)))

        expected = NORWEGIAN_ALPHABET[self.progress]
        if ch == expected:
            self.progress += 1
            if self.progress == len(NORWEGIAN_ALPHABET):
                self._reset_round()
                return "complete"
            if self.progress in MILESTONE_LETTER_COUNTS and \
                    self.progress not in self._milestones_fired:
                self._milestones_fired.add(self.progress)
                return "milestone"
            return None

        # Wrong letter: restart from scratch. If the mistaken key is itself
        # the alphabet's first letter, treat it as the start of a new
        # attempt rather than throwing it away.
        self._reset_round()
        if ch == NORWEGIAN_ALPHABET[0]:
            self.progress = 1
        return None

    def handle_backspace(self):
        if not self._undo_stack:
            return
        progress, milestones = self._undo_stack.pop()
        self.progress = progress
        self._milestones_fired = set(milestones)

    def _reset_round(self):
        self.progress = 0
        self._milestones_fired = set()
