/*
 * Alphabet Game (web version)
 * =============================
 * Direct port of alphabet_game.py - see that file's docstring for the full
 * design rationale. Short version: a quiet, always-running background game
 * that watches every letter the child types and tracks whether they're
 * working their way through the Norwegian alphabet **in order** - A
 * through Å, including Æ, Ø, Å (29 letters total).
 *
 * This module only tracks state and reports events - it has no idea about
 * Canvas, drawing, or emoji. app.js is responsible for reacting to the
 * events this returns (e.g. by triggering a star or a celebration
 * animation).
 */

class AlphabetGame {
  constructor() {
    this.progress = 0;
    this._milestonesFired = new Set();
    // One snapshot of {progress, milestonesFired} pushed before each letter
    // keystroke is processed, so handleBackspace() can restore exactly the
    // state that preceded it - this is what makes "type wrong, erase, type
    // right" work like real text editing rather than forcing a full restart
    // of the whole alphabet.
    this._undoStack = [];
  }

  /**
   * Call once per letter character the child types (skip digits/operators/
   * space/etc. - see module docstring). Returns one of:
   *
   *   "milestone" - the child just hit one of CONFIG.MILESTONE_LETTER_COUNTS;
   *     show a small "wow!" encouragement.
   *   "complete"  - the child just finished the whole alphabet in order;
   *     show the big celebration. Progress is automatically reset to zero
   *     afterward so they can play again.
   *   null        - nothing notable happened (either an ordinary correct
   *     letter with no milestone yet, or a wrong letter that silently reset
   *     progress - mistakes are never flagged, to keep things encouraging
   *     rather than punishing for a young child).
   */
  handleLetter(ch) {
    ch = ch.toUpperCase();
    if (!CONFIG.NORWEGIAN_ALPHABET.includes(ch)) return null;

    this._undoStack.push({
      progress: this.progress,
      milestonesFired: new Set(this._milestonesFired),
    });
    if (this._undoStack.length > CONFIG.MAX_UNDO_HISTORY) {
      this._undoStack.shift();
    }

    const expected = CONFIG.NORWEGIAN_ALPHABET[this.progress];
    if (ch === expected) {
      this.progress += 1;
      if (this.progress === CONFIG.NORWEGIAN_ALPHABET.length) {
        this._resetRound();
        return "complete";
      }
      if (
        CONFIG.MILESTONE_LETTER_COUNTS.has(this.progress) &&
        !this._milestonesFired.has(this.progress)
      ) {
        this._milestonesFired.add(this.progress);
        return "milestone";
      }
      return null;
    }

    // Wrong letter: restart from scratch. If the mistaken key is itself the
    // alphabet's first letter, treat it as the start of a new attempt
    // rather than throwing it away.
    this._resetRound();
    if (ch === CONFIG.NORWEGIAN_ALPHABET[0]) {
      this.progress = 1;
    }
    return null;
  }

  /**
   * Call once whenever the child erases a letter character (app.js is
   * responsible for only calling it for letters, not for erased digits/
   * operators/spaces, which never affected this game in the first place).
   * Undoes exactly the effect that letter's handleLetter() call had.
   */
  handleBackspace() {
    const snapshot = this._undoStack.pop();
    if (!snapshot) return;
    this.progress = snapshot.progress;
    this._milestonesFired = new Set(snapshot.milestonesFired);
  }

  _resetRound() {
    this.progress = 0;
    this._milestonesFired = new Set();
  }
}
