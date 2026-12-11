/*
 * Kids Letter Computer (web version) - main application logic
 * ===============================================================
 * Direct port of main.py - see that file's module docstring for the full
 * behavior spec (math annotation, color words, the alphabet game, the
 * Enter-bounce, etc). This file keeps the exact same state machine; only
 * the rendering (Canvas 2D instead of pygame Surfaces) and input handling
 * (native browser keyboard events instead of evdev) are different.
 *
 * Why native browser keyboard events are actually a *win*, not just a
 * port: the Pi 1 B+ version had to read raw evdev keycodes and hand-map
 * them to characters assuming a Norwegian physical keyboard layout (see
 * the old fb_backend.py). A browser's KeyboardEvent.key already reports
 * the correct Unicode character for whatever OS keyboard layout is
 * active - no keycode-mapping table needed at all, and it works correctly
 * regardless of which physical keyboard is plugged in.
 *
 * No mouse, no menus, no file access, nothing for a 4-year-old to break -
 * same as the Pi version. There IS one new thing the Pi version didn't
 * need: a "press to start" overlay (see index.html). Browsers require a
 * user gesture before they'll grant Fullscreen API access, so the app
 * can't silently take over the screen the instant the page loads the way
 * a pygame kiosk process can. That same click conveniently also solves a
 * second problem for free: if this page is embedded in an iframe (e.g.
 * the kiosk-rpi display screen), nothing focuses the iframe automatically,
 * so without a startup click, keyboard events typed by the child might
 * never reach this page at all. Requiring a click to start fixes both at
 * once.
 */

// --------------------------------------------------------------------------
// Safe math evaluation (no eval()/Function() - a small hand-written
// recursive-descent parser for +, -, *, / on plain numbers only)
// --------------------------------------------------------------------------

// Characters that can appear inside a math expression we try to evaluate
// (digits, the operators from CONFIG.OPERATOR_CHARS, a decimal point, and
// spaces) - same set main.py calls MATH_CHARSET.
const _MATH_CHARSET = new Set((CONFIG.OPERATOR_CHARS + "0123456789. ").split(""));

// Matches any maximal run of math-expression characters, wherever it
// occurs in a line (start, middle, or end) - e.g. in "abc3+4def5-2ghi"
// this finds "3+4" and "5-2" as separate candidate runs.
const _MATH_RUN_RE = /[0-9+\-*/. ]+/g;

function _tokenizeMath(s) {
  const tokens = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " ") {
      i++;
      continue;
    }
    if (c === "+" || c === "-" || c === "*" || c === "/") {
      tokens.push({ type: "op", value: c });
      i++;
      continue;
    }
    if (c >= "0" && c <= "9" || c === ".") {
      let j = i;
      while (j < s.length && ((s[j] >= "0" && s[j] <= "9") || s[j] === ".")) j++;
      const numStr = s.slice(i, j);
      if (!/\d/.test(numStr)) throw new Error("bad number literal");
      if ((numStr.match(/\./g) || []).length > 1) throw new Error("bad number literal");
      tokens.push({ type: "num", value: parseFloat(numStr) });
      i = j;
      continue;
    }
    throw new Error("unexpected character");
  }
  return tokens;
}

/**
 * Standard precedence recursive-descent parser: addSub -> term (+/-) term...
 * term -> factor (* or /) factor..., factor -> '-' factor | number. Mirrors
 * exactly what Python's ast module would accept/evaluate for main.py's
 * original _SAFE_OPS-restricted evaluator (binary +,-,*,/ and a single
 * leading unary minus) - anything else (e.g. "3++4", a stray trailing
 * operator) throws, just like the Python version's ast.parse would produce
 * a tree _eval_node() rejects.
 */
function _parseMath(tokens) {
  let pos = 0;
  const peek = () => tokens[pos];
  const advance = () => tokens[pos++];

  function parseFactor() {
    const t = peek();
    if (!t) throw new Error("unexpected end of expression");
    if (t.type === "op" && t.value === "-") {
      advance();
      return -parseFactor();
    }
    if (t.type === "num") {
      advance();
      return t.value;
    }
    throw new Error("unexpected token");
  }

  function parseTerm() {
    let value = parseFactor();
    while (peek() && peek().type === "op" && (peek().value === "*" || peek().value === "/")) {
      const op = advance().value;
      const rhs = parseFactor();
      value = op === "*" ? value * rhs : value / rhs;
    }
    return value;
  }

  function parseAddSub() {
    let value = parseTerm();
    while (peek() && peek().type === "op" && (peek().value === "+" || peek().value === "-")) {
      const op = advance().value;
      const rhs = parseTerm();
      value = op === "+" ? value + rhs : value - rhs;
    }
    return value;
  }

  const result = parseAddSub();
  if (pos !== tokens.length) throw new Error("trailing tokens");
  return result;
}

/**
 * Try to evaluate `exprText` as a simple arithmetic expression. Returns a
 * formatted value string (e.g. "7", "3.5"), or null if it isn't valid math
 * or contains no actual operator (a bare number like "5" is not treated as
 * "math" - there would be nothing to annotate).
 */
function computeValue(exprText) {
  const stripped = exprText.trim();
  if (!stripped) return null;
  if (![..."+-*/"].some((op) => stripped.includes(op))) return null;
  for (const ch of stripped) {
    if (!_MATH_CHARSET.has(ch)) return null;
  }
  let value;
  try {
    value = _parseMath(_tokenizeMath(stripped));
  } catch {
    return null;
  }
  if (!Number.isFinite(value)) return null; // e.g. division by zero
  if (Number.isInteger(value)) return String(value);
  return String(Math.round(value * 100) / 100);
}

/**
 * Find every separate, valid math expression anywhere in `text` (not just
 * at the end) - e.g. in "abc3+4def5-2ghi" this finds both "3+4" and "5-2",
 * in that order. Returns a list of {start, end, expr, value} - start/end
 * are the character offsets of the match within the original text (used to
 * tell a trailing match from a buried one) and expr/value are the trimmed
 * expression text and its computed answer. Runs that don't evaluate to a
 * valid expression (e.g. an incomplete "3+") are skipped.
 */
function findMathMatches(text) {
  const matches = [];
  _MATH_RUN_RE.lastIndex = 0;
  let m;
  while ((m = _MATH_RUN_RE.exec(text)) !== null) {
    const candidate = m[0].trim();
    if (!candidate) continue;
    const value = computeValue(candidate);
    if (value === null) continue;
    matches.push({ start: m.index, end: m.index + m[0].length, expr: candidate, value });
  }
  return matches;
}

/**
 * Turn a raw line of typed text into the row(s) it should be displayed as -
 * see main.py's annotated_rows_for() docstring for the full spec (merged
 * single trailing expression vs. multiple/buried expressions as separate
 * answer rows below the original line, capped at CONFIG.MAX_MATH_ANSWERS_SHOWN).
 */
function annotatedRowsFor(text) {
  const matches = findMathMatches(text);
  if (matches.length === 0) return [text];

  if (matches.length === 1) {
    const { start, end, expr, value } = matches[0];
    if (end === text.length) {
      const prefix = text.slice(0, start).replace(/\s+$/, "");
      const mathRow = `${expr}=${value}`;
      return prefix ? [prefix, mathRow] : [mathRow];
    }
  }

  let answerRows = matches.map(({ expr, value }) => `${expr}=${value}`);
  answerRows = answerRows.slice(-CONFIG.MAX_MATH_ANSWERS_SHOWN);
  return [text, ...answerRows];
}

// --------------------------------------------------------------------------
// Small helpers
// --------------------------------------------------------------------------

const _LETTER_CHARS = new Set("abcdefghijklmnopqrstuvwxyzæøå".split(""));

function _isAlpha(ch) {
  return _LETTER_CHARS.has(ch.toLowerCase());
}

/** Seconds, matching Python's time.time(). */
function _now() {
  return Date.now() / 1000;
}

function _randUniform(a, b) {
  return a + Math.random() * (b - a);
}

function _choice(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

/** Direct port of Python's colorsys.hsv_to_rgb (same algorithm, same
 * branch structure) - used for the celebration rainbow background sweep. */
function _hsvToRgb(h, s, v) {
  if (s === 0.0) return [v, v, v];
  const i = Math.floor(h * 6.0);
  const f = h * 6.0 - i;
  const p = v * (1.0 - s);
  const q = v * (1.0 - s * f);
  const t = v * (1.0 - s * (1.0 - f));
  switch (((i % 6) + 6) % 6) {
    case 0:
      return [v, t, p];
    case 1:
      return [q, v, p];
    case 2:
      return [p, v, t];
    case 3:
      return [p, q, v];
    case 4:
      return [t, p, v];
    case 5:
      return [v, p, q];
  }
}

function _rgbToCss(c) {
  return `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})`;
}

// --------------------------------------------------------------------------
// App state
// --------------------------------------------------------------------------

class KidsComputer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.width = canvas.width;
    this.height = canvas.height;

    this.history = []; // committed lines, oldest first (raw text, undecorated)
    this.currentLine = ""; // raw text of the line currently being typed

    this.capsMode = true; // letters default to CAPITALS; Shift toggles this

    this.lastKeyTime = _now();
    this.pendingEmptyEnter = false;

    this.bgFrom = _choice(CONFIG.BACKGROUND_PALETTE);
    this.bgTo = _choice(CONFIG.BACKGROUND_PALETTE);
    this.colorChangeStart = _now();
    this.colorChangeDuration = _randUniform(CONFIG.COLOR_MIN_SECONDS, CONFIG.COLOR_MAX_SECONDS);

    this.enterBounceStart = null; // set briefly when Enter commits a line

    this.emojiManager = new EmojiEffectManager();
    this.alphabetGame = new AlphabetGame();
    this.rainbowSweepUntil = null; // set to a future timestamp during celebration

    this._rowMetricsCache = new Map(); // "text|maxWidth" -> {scale, naturalWidth, naturalHeight}

    this._bindKeyboard();
  }

  // -- input handling ------------------------------------------------------

  /** Lock the current line into history (raw text - annotation with a math
   * answer, if any, is computed purely at display time) and start a fresh
   * line. */
  commitCurrentLine() {
    if (!this.currentLine) return;
    this.history.push(this.currentLine);
    this.currentLine = "";
    this.pendingEmptyEnter = false;
    this.enterBounceStart = _now();
  }

  handleEnter() {
    if (this.currentLine === "") {
      if (this.pendingEmptyEnter) {
        // Enter-Enter on an empty line -> clear everything
        this.history = [];
        this.currentLine = "";
        this.pendingEmptyEnter = false;
      } else {
        this.pendingEmptyEnter = true;
      }
    } else {
      this.commitCurrentLine();
    }
  }

  handleChar(ch) {
    this.pendingEmptyEnter = false;
    this.currentLine += ch;

    // Instant word-completion check: does the line now end with a
    // recognized Norwegian trigger word (lol, glad, hjerte, ...)? If so,
    // fire its emoji reaction right away - no need to wait for a pause,
    // since finishing a whole word is itself an unambiguous signal.
    const key = matchTrigger(this.currentLine);
    if (key !== null) {
      const origin = this._currentLineEndPosition();
      this.emojiManager.trigger(key, origin, this.width, this.height);
    }

    // Color words: typing a whole, standalone color word (rød, blå, ...)
    // immediately re-targets the background to that exact color and holds
    // it there for CONFIG.COLOR_WORD_HOLD_SECONDS. This reuses the very
    // same bgFrom/bgTo/colorChangeStart/colorChangeDuration state the
    // normal slow drift already uses (see updateBackground()), so it gets
    // the same smooth crossfade in, "holds" for the duration, and then
    // falls back into the normal random drift on its own.
    const word = trailingWord(this.currentLine);
    if (word !== null) {
      const color = CONFIG.COLOR_WORDS[word];
      if (color !== undefined) {
        this.bgFrom = this.bgTo;
        this.bgTo = color;
        this.colorChangeStart = _now();
        this.colorChangeDuration = CONFIG.COLOR_WORD_HOLD_SECONDS;
      }
    }

    // Alphabet game: every letter key (not digits/operators/space) feeds
    // the background "type the alphabet in order" tracker.
    if (_isAlpha(ch)) {
      const event = this.alphabetGame.handleLetter(ch);
      if (event === "milestone") {
        this.emojiManager.triggerMilestone(this.width, this.height);
      } else if (event === "complete") {
        this.emojiManager.triggerCelebration(this.width, this.height);
        this.rainbowSweepUntil = _now() + CONFIG.RAINBOW_SWEEP_SECONDS;
      }
    }
  }

  /** Approximate (x, y) of the text cursor at the end of the line
   * currently being typed, in screen coordinates - used as the launch
   * point for the "zoom out of the word" emoji effect. */
  _currentLineEndPosition() {
    const lineHeight = this.height / CONFIG.HISTORY_LINES;
    const leftX = this.width * CONFIG.LEFT_MARGIN_RATIO;
    const rows = this.visibleRows();
    const rowIndex = Math.max(0, rows.length - 1);
    const totalHeight = rows.length ? lineHeight * rows.length : 0;
    const startY = rows.length ? (this.height - totalHeight) / 2 : 0;
    const y = startY + rowIndex * lineHeight + lineHeight / 2;

    const fontSize = lineHeight * 0.6;
    this.ctx.font = `bold ${fontSize}px ${CONFIG.FONT_FAMILY}`;
    const textWidth = this.currentLine ? this.ctx.measureText(this.currentLine).width : 0;
    const x = Math.min(leftX + textWidth, this.width - 1);
    return [x, y];
  }

  handleBackspace() {
    this.pendingEmptyEnter = false;
    if (!this.currentLine) return;
    const erasedCh = this.currentLine[this.currentLine.length - 1];
    this.currentLine = this.currentLine.slice(0, -1);

    // Keep the alphabet game in sync with manual corrections - see
    // alphabet_game.js's AlphabetGame.handleBackspace().
    if (_isAlpha(erasedCh)) {
      this.alphabetGame.handleBackspace();
    }
  }

  toggleCaps() {
    this.capsMode = !this.capsMode;
  }

  _bindKeyboard() {
    window.addEventListener("keydown", (e) => {
      // Ignore the browser's own key-repeat - pygame's event queue only
      // ever fired one KEYDOWN per physical press, and the original design
      // (Shift as a toggle, not a hold) depends on that.
      if (e.repeat) return;

      this.lastKeyTime = _now();

      if (e.key === "Shift") {
        // Shift is a toggle here, not a hold-down modifier: press it once
        // to switch between CAPITALS (the default) and lowercase. This is
        // deliberately simpler than how Shift works on a normal keyboard.
        this.toggleCaps();
        e.preventDefault();
        return;
      }

      if (e.key === "Enter") {
        this.handleEnter();
        e.preventDefault();
        return;
      }

      if (e.key === "Backspace") {
        this.handleBackspace();
        e.preventDefault();
        return;
      }

      // No special handling for Escape: the Fullscreen API already exits
      // fullscreen on Escape by itself (browsers don't allow that to be
      // overridden), which is the only "quit" concept that makes sense for
      // a web page - there's no separate process to kill the way there was
      // on the Pi. (The kiosk-rpi deployment's own F2 hotkey, handled
      // entirely outside this page, is what returns to its config menu.)
      if (e.key === "Escape") return;

      const raw = e.key;
      if (raw.length !== 1) return; // ignore Tab, Arrow keys, F-keys, etc.
      const base = raw.toLowerCase();
      if (!CONFIG.ALLOWED_CHARS.has(base)) return;

      // Case is controlled entirely by our own capsMode toggle, not by
      // whatever the OS/keyboard layout thinks Shift is doing - so caps
      // mode is on by default without the child needing to hold anything
      // down, exactly like the Pi version.
      const ch = _isAlpha(raw) ? (this.capsMode ? raw.toUpperCase() : raw.toLowerCase()) : raw;
      this.handleChar(ch);
      e.preventDefault();
    });
  }

  // -- background color ------------------------------------------------------

  updateBackground() {
    const now = _now();

    if (this.rainbowSweepUntil !== null) {
      const remaining = this.rainbowSweepUntil - now;
      if (remaining <= 0) {
        // Sweep finished - hand back off to the normal random drift,
        // starting fresh from whatever color the sweep ended on so
        // there's no visible jump.
        this.rainbowSweepUntil = null;
        this.bgFrom = this.bgTo;
        this.colorChangeStart = now;
        this.colorChangeDuration = _randUniform(CONFIG.COLOR_MIN_SECONDS, CONFIG.COLOR_MAX_SECONDS);
      } else {
        const elapsed = CONFIG.RAINBOW_SWEEP_SECONDS - remaining;
        const hue = (elapsed / CONFIG.RAINBOW_CYCLE_SECONDS) % 1.0;
        const [r, g, b] = _hsvToRgb(hue, 0.65, 1.0);
        const color = [Math.floor(r * 255), Math.floor(g * 255), Math.floor(b * 255)];
        // Keep bgTo in sync so a smooth handoff back to the normal drift
        // (above) picks up from here, not from a stale value.
        this.bgTo = color;
        return color;
      }
    }

    let elapsed = now - this.colorChangeStart;
    if (elapsed >= this.colorChangeDuration) {
      this.bgFrom = this.bgTo;
      this.bgTo = _choice(CONFIG.BACKGROUND_PALETTE);
      this.colorChangeStart = now;
      this.colorChangeDuration = _randUniform(CONFIG.COLOR_MIN_SECONDS, CONFIG.COLOR_MAX_SECONDS);
      elapsed = 0;
    }

    const fadeT = CONFIG.COLOR_FADE_SECONDS > 0 ? Math.min(1.0, elapsed / CONFIG.COLOR_FADE_SECONDS) : 1.0;
    return this.bgFrom.map((a, i) => Math.floor(a + (this.bgTo[i] - a) * fadeT));
  }

  static textColorFor(bg) {
    const luminance = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2];
    return luminance > 150 ? [20, 20, 20] : [255, 255, 255];
  }

  /** A small vertical offset (added to every row's y position) that eases
   * from 0 down to a peak and back to 0 over CONFIG.ENTER_BOUNCE_SECONDS,
   * right after Enter commits a line - a quick, visible "nod" so a line
   * break is never silent. Returns 0 once the bounce has finished (and
   * clears the state so we stop computing it every frame). */
  _enterBounceOffset() {
    if (this.enterBounceStart === null) return 0;
    const age = _now() - this.enterBounceStart;
    if (age >= CONFIG.ENTER_BOUNCE_SECONDS) {
      this.enterBounceStart = null;
      return 0;
    }
    const t = age / CONFIG.ENTER_BOUNCE_SECONDS;
    const lineHeight = this.height / CONFIG.HISTORY_LINES;
    const amplitude = lineHeight * CONFIG.ENTER_BOUNCE_FRACTION;
    return amplitude * Math.sin(t * Math.PI);
  }

  // -- drawing ---------------------------------------------------------------

  /** Build the list of display rows (already split/annotated for math) and
   * return the last CONFIG.HISTORY_LINES of them. See main.py's
   * visible_rows() docstring for the full rationale. */
  visibleRows() {
    let rows = [];
    for (const line of this.history) {
      rows = rows.concat(annotatedRowsFor(line));
    }

    if (this.currentLine) {
      const idle = _now() - this.lastKeyTime;
      if (idle >= CONFIG.MATH_ANNOTATE_DELAY_SECONDS) {
        rows = rows.concat(annotatedRowsFor(this.currentLine));
      } else {
        rows.push(this.currentLine);
      }
    }

    return rows.slice(-CONFIG.HISTORY_LINES);
  }

  /** Measure (and cache) how a row of text needs to be scaled down to fit
   * maxWidth at the given font size - avoids re-measuring text that hasn't
   * changed since the last frame. Mirrors _rendered_row()'s caching intent
   * in main.py, though text measurement itself is cheap enough in a
   * browser that this is mostly just a tidy structural match, not a hard
   * performance requirement the way it was on the Pi 1 B+. */
  _rowMetrics(rowText, fontSizePx, maxWidth) {
    const key = `${rowText}|${fontSizePx}|${maxWidth}`;
    const cached = this._rowMetricsCache.get(key);
    if (cached) return cached;

    this.ctx.font = `bold ${fontSizePx}px ${CONFIG.FONT_FAMILY}`;
    let naturalWidth = 0;
    let naturalHeight = fontSizePx; // sensible fallback for blank rows
    if (rowText) {
      const m = this.ctx.measureText(rowText);
      naturalWidth = m.width;
      const h = (m.actualBoundingBoxAscent || 0) + (m.actualBoundingBoxDescent || 0);
      if (h > 0) naturalHeight = h;
    }
    const scale = naturalWidth > maxWidth && naturalWidth > 0 ? maxWidth / naturalWidth : 1;

    const metrics = { scale, naturalWidth, naturalHeight };
    if (this._rowMetricsCache.size > 500) this._rowMetricsCache.clear();
    this._rowMetricsCache.set(key, metrics);
    return metrics;
  }

  draw(bgColor) {
    const ctx = this.ctx;
    ctx.fillStyle = _rgbToCss(bgColor);
    ctx.fillRect(0, 0, this.width, this.height);
    const textColor = _rgbToCss(KidsComputer.textColorFor(bgColor));

    const rows = this.visibleRows();
    const lineHeight = this.height / CONFIG.HISTORY_LINES;
    const fontSize = lineHeight * 0.6;
    const leftX = this.width * CONFIG.LEFT_MARGIN_RATIO;
    const maxWidth = this.width - 2 * leftX;

    // Render only the rows we have, vertically centered as a group but
    // left-aligned horizontally (text grows to the right, like writing).
    const totalHeight = rows.length ? lineHeight * rows.length : 0;
    const startY = rows.length ? (this.height - totalHeight) / 2 : 0;
    const bounceOffset = this._enterBounceOffset();

    ctx.textBaseline = "top";
    for (let i = 0; i < rows.length; i++) {
      const rowText = rows[i];
      const { scale, naturalHeight } = this._rowMetrics(rowText, fontSize, maxWidth);
      const visualHeight = naturalHeight * scale;
      const y = startY + i * lineHeight + (lineHeight - visualHeight) / 2 + bounceOffset;

      ctx.save();
      ctx.translate(leftX, y);
      ctx.scale(scale, scale);
      ctx.font = `bold ${fontSize}px ${CONFIG.FONT_FAMILY}`;
      ctx.fillStyle = textColor;
      ctx.fillText(rowText, 0, 0);
      ctx.restore();
    }

    this.emojiManager.draw(ctx);
  }

  // -- resize / lifecycle ------------------------------------------------

  handleResize(width, height) {
    this.width = width;
    this.height = height;
    this.canvas.width = width;
    this.canvas.height = height;
    this._rowMetricsCache.clear();
    this.emojiManager.handleResize();
  }

  // -- main loop ------------------------------------------------------------

  start() {
    let lastTimestamp = performance.now();
    const loop = (timestamp) => {
      const dt = (timestamp - lastTimestamp) / 1000;
      lastTimestamp = timestamp;

      // Note: there's no auto-commit-to-history on a pause. The current
      // line stays live (editable) until Enter is pressed; a pause only
      // triggers the math "=answer" display annotation (handled inside
      // visibleRows()), so typing more after a pause continues to extend
      // the real underlying text.

      this.emojiManager.update(dt);
      const bgColor = this.updateBackground();
      this.draw(bgColor);

      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
}
