/*
 * Central configuration for Kids Letter Computer (web version)
 * ===============================================================
 * Direct port of config.py - every tunable number, duration, color, and
 * threshold used by the app lives here, exactly like the Python version.
 * See config.py for the original comments/rationale behind each value;
 * only values actually used by the web port are kept.
 */
const CONFIG = {
  HISTORY_LINES: 3,

  MATH_ANNOTATE_DELAY_SECONDS: 5.0,

  LEFT_MARGIN_RATIO: 0.05,

  COLOR_MIN_SECONDS: 15,
  COLOR_MAX_SECONDS: 20,
  COLOR_FADE_SECONDS: 1.2,

  RAINBOW_SWEEP_SECONDS: 20.0,
  RAINBOW_CYCLE_SECONDS: 3.0,

  ENTER_BOUNCE_SECONDS: 0.3,
  ENTER_BOUNCE_FRACTION: 0.12,

  COLOR_WORD_HOLD_SECONDS: 60.0,
  COLOR_WORDS: {
    "rød": [229, 57, 53],
    "blå": [33, 150, 243],
    "lyseblå": [100, 181, 246],
    "mørkeblå": [13, 71, 161],
    "grønn": [67, 160, 71],
    "lysegrønn": [139, 195, 74],
    "gul": [253, 216, 53],
    "oransje": [255, 152, 0],
    "lilla": [156, 39, 176],
    "fiolett": [156, 39, 176],
    "rosa": [244, 143, 177],
    "turkis": [0, 172, 193],
    "brun": [121, 85, 72],
    "svart": [40, 40, 40],
    "hvit": [250, 250, 250],
    "grå": [158, 158, 158],
  },

  BACKGROUND_PALETTE: [
    [255, 209, 102],
    [6, 214, 160],
    [17, 138, 178],
    [239, 71, 111],
    [7, 59, 76],
    [255, 159, 28],
    [131, 56, 236],
    [58, 134, 255],
    [56, 176, 0],
    [255, 89, 94],
  ],

  // Only these characters can ever be typed/shown (checked against the
  // lowercase form; actual displayed case is controlled by caps_mode).
  ALLOWED_CHARS: new Set("abcdefghijklmnopqrstuvwxyzæøå0123456789+-*/ ".split("")),

  QUIT_HOLD_SECONDS: 3.0,

  // Web fonts: a highly legible sans-serif family stack - DejaVu Sans
  // first (same face the Pi version used, and commonly preinstalled on
  // Linux/Raspberry Pi OS), falling back to whatever the browser has. Bold
  // weight is applied separately via the canvas font string (e.g.
  // `bold ${size}px ${CONFIG.FONT_FAMILY}`) rather than baked into this
  // name, since "<Font> Bold" isn't a real distinct family on most systems.
  // No TTF file juggling like the Pi version needed - the browser handles
  // font loading/fallback.
  FONT_FAMILY: '"DejaVu Sans", Arial, Helvetica, sans-serif',

  OPERATOR_CHARS: "+-*/",

  MAX_MATH_ANSWERS_SHOWN: 2,

  // emoji.js
  BASE_EMOJI_PX: 240,
  SCALE_STEPS: 10,

  ZOOM_DURATION_SECONDS: 1.3,
  ZOOM_FADE_START_FRACTION: 0.65,
  ZOOM_MAX_SIZE_FRACTION: 0.95,
  ZOOM_MIN_SIZE_PX: 40,

  RISE_DURATION_SECONDS: 2.6,
  RISE_BUBBLE_COUNT: 6,
  RISE_BUBBLE_SIZE_FRACTION: 0.11,
  RISE_FADE_START_FRACTION: 0.7,
  RISE_HORIZONTAL_DRIFT_PX: 18,

  MAX_ACTIVE_EFFECTS: 2,

  NAME_FIRE_CHANCE: 1.0,
  WORD_FIRE_CHANCE: 1.0,

  GENERIC_EXCLUDE_KEYS: ["sad"],

  CELEBRATION_KEYS: ["star", "heart", "star", "party", "heart", "star"],

  // alphabet_game.js
  NORWEGIAN_ALPHABET: "ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ",
  MILESTONE_LETTER_COUNTS: new Set([5, 10, 15, 20, 25]),
  MAX_UNDO_HISTORY: 500,
};
