"""
Emoji reactions for Kids Letter Computer
==========================================
Fully offline, hand-drawn "emoji" reactions that pop up when the child types
a recognized Norwegian word (e.g. typing "lol" triggers a laughing face).

Design constraints this file is built around:

 - The Raspberry Pi runs with **no internet access, ever** - so there's no
   downloading emoji images or fonts at runtime. Every emoji is drawn from
   scratch with plain pygame shapes (circles, polygons, arcs) the first time
   it's needed, then cached and reused - cheap enough to run smoothly even
   on an original Raspberry Pi 1 / Zero.
 - No color-emoji font is required either (those are large, slow to
   rasterize on old hardware, and inconsistent across pygame/SDL_ttf
   versions) - hand-drawn shapes look the same on every Pi model.
 - Two animation styles, chosen at random each time so repeat play stays
   fresh:
     - "zoom": the emoji appears where the word was typed and scales up
       until it fills the screen, then fades out.
     - "rise": a handful of small emoji drift up from the bottom of the
       screen and fade out near the top, like chat reaction bursts (e.g.
       Microsoft Teams).
 - A trigger word must appear as its own standalone run of letters (i.e.
   bounded by the start of the line or a non-letter character such as a
   space or digit) - so "glad" triggers, but "gladere" does not (the word
   isn't finished), and typing on past "glad" into "gladere" does not
   re-trigger anything. This keeps triggers predictable for a young child:
   the reaction always appears right as they finish typing a whole word.
 - Beyond the specific, hand-picked TRIGGER_WORDS below, two much bigger
   offline lists in vocab.py also get a reaction: NAMES (a broad mix of
   Norwegian, Muslim/Arabic/Somali/Pakistani/Kurdish/Turkish, English, and
   other names common in a diverse neighborhood like Groruddalen) and WORDS
   (a few hundred everyday Norwegian words). These fire a *random* generic
   emoji (see GENERIC_KEYS) rather than a specific one, and only part of the
   time (see NAME_FIRE_CHANCE / WORD_FIRE_CHANCE below) - firing on literally
   every single recognized word would turn typing into constant visual
   noise, which isn't the goal for a 4-year-old. See vocab.py's own
   docstring for how to make these lists much bigger if you want to.

Everything here is rendered with simple pygame drawing primitives onto a
small square surface once, then scaled with cheap, pre-computed steps - no
per-frame smoothscale of a huge image, which is what would be slow on a
Pi 1/Zero.
"""

import random
import re

import pygame

import vocab
from config import *  # noqa: F401,F403 - all tunable values; see config.py

# --------------------------------------------------------------------------
# Hand-drawn emoji shapes
# --------------------------------------------------------------------------
# Each drawer takes (surface, px) and draws into a `px` x `px` transparent
# square using plain shapes. Coordinates are expressed as fractions of `px`
# via the _pt()/_len() helpers so the same drawer works at any resolution.


def _pt(px, fx, fy):
    """Fraction-of-canvas (fx, fy) -> integer pixel coordinates."""
    return (int(px * fx), int(px * fy))


def _len(px, f):
    """Fraction-of-canvas length -> integer pixel length (min 1)."""
    return max(1, int(px * f))


def _face(surface, px, skin_color):
    pygame.draw.circle(surface, skin_color, _pt(px, 0.5, 0.5), _len(px, 0.46))


def draw_laughing(surface, px):
    """lol / haha / morsom / gøy"""
    _face(surface, px, (255, 209, 92))
    eye_color = (60, 40, 20)
    # Closed, happy "^  ^" eyes as small arcs.
    for cx in (0.33, 0.67):
        rect = pygame.Rect(0, 0, _len(px, 0.16), _len(px, 0.12))
        rect.center = _pt(px, cx, 0.42)
        pygame.draw.arc(surface, eye_color, rect, 3.6, 5.8, max(2, px // 30))
    # Big open laughing mouth.
    mouth_rect = pygame.Rect(0, 0, _len(px, 0.42), _len(px, 0.32))
    mouth_rect.center = _pt(px, 0.5, 0.62)
    pygame.draw.ellipse(surface, (120, 30, 30), mouth_rect)
    tongue_rect = pygame.Rect(0, 0, _len(px, 0.22), _len(px, 0.14))
    tongue_rect.center = _pt(px, 0.5, 0.74)
    pygame.draw.ellipse(surface, (230, 100, 120), tongue_rect)


def draw_smiley(surface, px):
    """glad / kul"""
    _face(surface, px, (255, 209, 92))
    eye_color = (60, 40, 20)
    for cx in (0.34, 0.66):
        pygame.draw.circle(surface, eye_color, _pt(px, cx, 0.42), _len(px, 0.045))
    rect = pygame.Rect(0, 0, _len(px, 0.4), _len(px, 0.3))
    rect.center = _pt(px, 0.5, 0.52)
    pygame.draw.arc(surface, (150, 40, 30), rect, 3.5, 6.0, max(2, px // 22))


def draw_heart(surface, px):
    """hjerte / elsker / kjærlighet"""
    color = (235, 50, 85)
    r = _len(px, 0.24)
    pygame.draw.circle(surface, color, _pt(px, 0.33, 0.4), r)
    pygame.draw.circle(surface, color, _pt(px, 0.67, 0.4), r)
    points = [
        _pt(px, 0.12, 0.45),
        _pt(px, 0.5, 0.92),
        _pt(px, 0.88, 0.45),
    ]
    pygame.draw.polygon(surface, color, points)


def draw_sun(surface, px):
    """sol"""
    color = (255, 186, 8)
    center = _pt(px, 0.5, 0.5)
    for i in range(8):
        import math
        angle = i * (math.pi / 4)
        inner = (center[0] + int(_len(px, 0.3) * math.cos(angle)),
                 center[1] + int(_len(px, 0.3) * math.sin(angle)))
        outer = (center[0] + int(_len(px, 0.47) * math.cos(angle)),
                 center[1] + int(_len(px, 0.47) * math.sin(angle)))
        pygame.draw.line(surface, color, inner, outer, max(3, px // 16))
    pygame.draw.circle(surface, color, center, _len(px, 0.26))


def draw_star(surface, px):
    """stjerne / wow"""
    import math
    color = (255, 209, 48)
    cx, cy = 0.5, 0.5
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * (math.pi / 5)
        radius = 0.46 if i % 2 == 0 else 0.2
        points.append(_pt(px, cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    pygame.draw.polygon(surface, color, points)


def draw_sad(surface, px):
    """trist / lei"""
    _face(surface, px, (138, 180, 248))
    eye_color = (30, 30, 60)
    for cx in (0.34, 0.66):
        pygame.draw.circle(surface, eye_color, _pt(px, cx, 0.42), _len(px, 0.045))
    rect = pygame.Rect(0, 0, _len(px, 0.4), _len(px, 0.3))
    rect.center = _pt(px, 0.5, 0.78)
    pygame.draw.arc(surface, (40, 40, 90), rect, 0.3, 2.8, max(2, px // 22))
    # A single tear.
    pygame.draw.ellipse(surface, (80, 160, 235), pygame.Rect(
        *_pt(px, 0.28, 0.48), _len(px, 0.06), _len(px, 0.12)))


def draw_party(surface, px):
    """hurra / bursdag"""
    colors = [(255, 99, 97), (255, 209, 102), (6, 214, 160), (58, 134, 255), (131, 56, 236)]
    random.Random(1).shuffle(colors)
    # Confetti dots scattered around.
    for i, (fx, fy) in enumerate([
        (0.2, 0.2), (0.75, 0.18), (0.1, 0.55), (0.85, 0.5), (0.3, 0.85),
        (0.65, 0.8), (0.5, 0.15), (0.9, 0.85), (0.12, 0.85), (0.55, 0.45),
    ]):
        pygame.draw.circle(surface, colors[i % len(colors)], _pt(px, fx, fy), _len(px, 0.045))
    # A party horn/cone in the middle.
    points = [_pt(px, 0.5, 0.15), _pt(px, 0.3, 0.85), _pt(px, 0.7, 0.85)]
    pygame.draw.polygon(surface, (255, 159, 28), points)
    for fy in (0.35, 0.55, 0.72):
        pygame.draw.line(surface, (255, 255, 255), _pt(px, 0.5, fy), _pt(px, 0.5, fy), 1)


def draw_cat(surface, px):
    """katt"""
    color = (247, 165, 104)
    _face(surface, px, color)
    ears = [
        [_pt(px, 0.14, 0.22), _pt(px, 0.3, 0.05), _pt(px, 0.36, 0.3)],
        [_pt(px, 0.86, 0.22), _pt(px, 0.7, 0.05), _pt(px, 0.64, 0.3)],
    ]
    for ear in ears:
        pygame.draw.polygon(surface, color, ear)
    eye_color = (40, 30, 20)
    for cx in (0.35, 0.65):
        pygame.draw.circle(surface, eye_color, _pt(px, cx, 0.45), _len(px, 0.05))
    pygame.draw.polygon(surface, (235, 110, 110), [
        _pt(px, 0.47, 0.58), _pt(px, 0.53, 0.58), _pt(px, 0.5, 0.63)])
    for side in (-1, 1):
        for dy in (-0.03, 0.0, 0.03):
            pygame.draw.line(
                surface, (90, 70, 50),
                _pt(px, 0.5, 0.62 + dy),
                _pt(px, 0.5 + side * 0.3, 0.6 + dy), max(1, px // 80))


def draw_dog(surface, px):
    """hund"""
    color = (196, 148, 96)
    _face(surface, px, color)
    ears = [
        pygame.Rect(*_pt(px, 0.08, 0.3), _len(px, 0.2), _len(px, 0.32)),
        pygame.Rect(*_pt(px, 0.72, 0.3), _len(px, 0.2), _len(px, 0.32)),
    ]
    for ear in ears:
        pygame.draw.ellipse(surface, (140, 100, 65), ear)
    eye_color = (40, 25, 15)
    for cx in (0.36, 0.64):
        pygame.draw.circle(surface, eye_color, _pt(px, cx, 0.42), _len(px, 0.045))
    snout = pygame.Rect(0, 0, _len(px, 0.3), _len(px, 0.2))
    snout.center = _pt(px, 0.5, 0.65)
    pygame.draw.ellipse(surface, (230, 210, 180), snout)
    pygame.draw.circle(surface, (40, 25, 15), _pt(px, 0.5, 0.6), _len(px, 0.035))


def draw_cake(surface, px):
    """kake"""
    base = pygame.Rect(*_pt(px, 0.2, 0.55), _len(px, 0.6), _len(px, 0.3))
    pygame.draw.rect(surface, (235, 180, 200), base, border_radius=_len(px, 0.04))
    icing = pygame.Rect(*_pt(px, 0.2, 0.5), _len(px, 0.6), _len(px, 0.12))
    pygame.draw.ellipse(surface, (255, 240, 245), icing)
    for fx in (0.3, 0.5, 0.7):
        pygame.draw.line(surface, (255, 215, 60), _pt(px, fx, 0.5), _pt(px, fx, 0.36), max(2, px // 40))
        pygame.draw.circle(surface, (255, 140, 40), _pt(px, fx, 0.32), _len(px, 0.025))


def draw_moon(surface, px):
    """måne"""
    color = (255, 243, 176)
    pygame.draw.circle(surface, color, _pt(px, 0.47, 0.5), _len(px, 0.4))
    # Carve a crescent by drawing a background-colored circle offset to one
    # side - callers composite onto a transparent surface, so we "cut" by
    # drawing with alpha-zero via a separate mask circle colored to match
    # transparency isn't possible with simple draw calls, so instead offset
    # a slightly smaller circle in a muted shade to suggest the crescent's
    # shadow edge without needing true subtractive blending.
    pygame.draw.circle(surface, (235, 225, 150), _pt(px, 0.58, 0.44), _len(px, 0.33))


def draw_rainbow(surface, px):
    """regnbue"""
    colors = [(239, 71, 111), (255, 159, 28), (255, 209, 102),
              (6, 214, 160), (17, 138, 178), (131, 56, 236)]
    base_rect = pygame.Rect(0, 0, _len(px, 0.9), _len(px, 0.9))
    base_rect.center = _pt(px, 0.5, 0.95)
    width_step = _len(px, 0.06)
    for i, color in enumerate(colors):
        rect = base_rect.inflate(-2 * i * width_step, -2 * i * width_step)
        pygame.draw.arc(surface, color, rect, 3.14159, 2 * 3.14159, width_step)


def draw_flower(surface, px):
    """blomst"""
    petal_color = (255, 128, 191)
    center = (0.5, 0.45)
    for dx, dy in [(-0.18, 0), (0.18, 0), (0, -0.18), (0, 0.18),
                   (-0.13, -0.13), (0.13, 0.13), (-0.13, 0.13), (0.13, -0.13)]:
        pygame.draw.circle(surface, petal_color, _pt(px, center[0] + dx, center[1] + dy), _len(px, 0.15))
    pygame.draw.circle(surface, (255, 209, 48), _pt(px, *center), _len(px, 0.14))
    pygame.draw.line(surface, (76, 175, 80), _pt(px, 0.5, 0.58), _pt(px, 0.5, 0.95), max(3, px // 20))


def draw_fish(surface, px):
    """fisk"""
    color = (72, 167, 255)
    body = pygame.Rect(0, 0, _len(px, 0.55), _len(px, 0.36))
    body.center = _pt(px, 0.45, 0.5)
    pygame.draw.ellipse(surface, color, body)
    tail = [_pt(px, 0.72, 0.5), _pt(px, 0.92, 0.32), _pt(px, 0.92, 0.68)]
    pygame.draw.polygon(surface, color, tail)
    pygame.draw.circle(surface, (20, 30, 40), _pt(px, 0.3, 0.46), _len(px, 0.035))


def draw_music(surface, px):
    """musikk"""
    color = (131, 56, 236)
    pygame.draw.circle(surface, color, _pt(px, 0.33, 0.72), _len(px, 0.1))
    pygame.draw.circle(surface, color, _pt(px, 0.68, 0.62), _len(px, 0.1))
    pygame.draw.line(surface, color, _pt(px, 0.41, 0.72), _pt(px, 0.41, 0.2), max(3, px // 22))
    pygame.draw.line(surface, color, _pt(px, 0.76, 0.62), _pt(px, 0.76, 0.14), max(3, px // 22))
    pygame.draw.line(surface, color, _pt(px, 0.41, 0.2), _pt(px, 0.76, 0.14), max(3, px // 22))
    pygame.draw.line(surface, color, _pt(px, 0.41, 0.3), _pt(px, 0.76, 0.24), max(3, px // 22))


def draw_fire(surface, px):
    """ild / brann"""
    outer = [
        _pt(px, 0.5, 0.08), _pt(px, 0.72, 0.4), _pt(px, 0.66, 0.4),
        _pt(px, 0.82, 0.65), _pt(px, 0.5, 0.95), _pt(px, 0.18, 0.65),
        _pt(px, 0.34, 0.4), _pt(px, 0.28, 0.4),
    ]
    pygame.draw.polygon(surface, (255, 110, 40), outer)
    inner = [
        _pt(px, 0.5, 0.35), _pt(px, 0.62, 0.55), _pt(px, 0.5, 0.82), _pt(px, 0.38, 0.55),
    ]
    pygame.draw.polygon(surface, (255, 209, 48), inner)


def draw_thumbsup(surface, px):
    """bra / supert / flink / topp"""
    skin = (255, 205, 148)
    fist = pygame.Rect(0, 0, _len(px, 0.38), _len(px, 0.34))
    fist.center = _pt(px, 0.54, 0.7)
    pygame.draw.rect(surface, skin, fist, border_radius=_len(px, 0.08))
    thumb = pygame.Rect(0, 0, _len(px, 0.16), _len(px, 0.4))
    thumb.center = _pt(px, 0.4, 0.38)
    pygame.draw.rect(surface, skin, thumb, border_radius=_len(px, 0.08))
    for fy in (0.6, 0.7, 0.8):
        pygame.draw.line(surface, (210, 160, 110), _pt(px, 0.42, fy), _pt(px, 0.7, fy), max(1, px // 60))


def draw_balloon(surface, px):
    """ballong"""
    color = (255, 99, 132)
    body = pygame.Rect(0, 0, _len(px, 0.5), _len(px, 0.62))
    body.center = _pt(px, 0.5, 0.4)
    pygame.draw.ellipse(surface, color, body)
    pygame.draw.polygon(surface, color, [
        _pt(px, 0.46, 0.68), _pt(px, 0.54, 0.68), _pt(px, 0.5, 0.76)])
    pygame.draw.line(surface, (120, 120, 120), _pt(px, 0.5, 0.76), _pt(px, 0.5, 0.98), max(2, px // 60))


def draw_gift(surface, px):
    """gave / pakke"""
    box_color = (229, 57, 53)
    ribbon_color = (255, 235, 59)
    box = pygame.Rect(*_pt(px, 0.22, 0.42), _len(px, 0.56), _len(px, 0.46))
    pygame.draw.rect(surface, box_color, box, border_radius=_len(px, 0.03))
    pygame.draw.rect(surface, ribbon_color, pygame.Rect(*_pt(px, 0.46, 0.42), _len(px, 0.08), _len(px, 0.46)))
    lid = pygame.Rect(*_pt(px, 0.18, 0.34), _len(px, 0.64), _len(px, 0.12))
    pygame.draw.rect(surface, box_color, lid, border_radius=_len(px, 0.03))
    pygame.draw.rect(surface, ribbon_color, pygame.Rect(*_pt(px, 0.46, 0.34), _len(px, 0.08), _len(px, 0.12)))
    pygame.draw.circle(surface, ribbon_color, _pt(px, 0.42, 0.3), _len(px, 0.07))
    pygame.draw.circle(surface, ribbon_color, _pt(px, 0.58, 0.3), _len(px, 0.07))


def draw_rocket(surface, px):
    """rakett"""
    body_color = (224, 224, 224)
    nose = [_pt(px, 0.5, 0.08), _pt(px, 0.36, 0.45), _pt(px, 0.64, 0.45)]
    pygame.draw.polygon(surface, (229, 57, 53), nose)
    body = pygame.Rect(*_pt(px, 0.36, 0.42), _len(px, 0.28), _len(px, 0.36))
    pygame.draw.rect(surface, body_color, body, border_radius=_len(px, 0.06))
    pygame.draw.circle(surface, (33, 150, 243), _pt(px, 0.5, 0.56), _len(px, 0.07))
    fin_l = [_pt(px, 0.36, 0.72), _pt(px, 0.22, 0.9), _pt(px, 0.36, 0.82)]
    fin_r = [_pt(px, 0.64, 0.72), _pt(px, 0.78, 0.9), _pt(px, 0.64, 0.82)]
    pygame.draw.polygon(surface, (229, 57, 53), fin_l)
    pygame.draw.polygon(surface, (229, 57, 53), fin_r)
    flame = [_pt(px, 0.44, 0.8), _pt(px, 0.56, 0.8), _pt(px, 0.5, 0.98)]
    pygame.draw.polygon(surface, (255, 152, 0), flame)


def draw_crown(surface, px):
    """konge / dronning / prinsesse"""
    color = (255, 209, 48)
    points = [
        _pt(px, 0.15, 0.7), _pt(px, 0.25, 0.35), _pt(px, 0.4, 0.55),
        _pt(px, 0.5, 0.28), _pt(px, 0.6, 0.55), _pt(px, 0.75, 0.35),
        _pt(px, 0.85, 0.7),
    ]
    pygame.draw.polygon(surface, color, points)
    base = pygame.Rect(*_pt(px, 0.15, 0.68), _len(px, 0.7), _len(px, 0.12))
    pygame.draw.rect(surface, color, base)
    for fx in (0.25, 0.5, 0.75):
        pygame.draw.circle(surface, (235, 50, 85), _pt(px, fx, 0.4), _len(px, 0.04))


def draw_butterfly(surface, px):
    """sommerfugl"""
    wing_color = (131, 56, 236)
    pygame.draw.ellipse(surface, wing_color, pygame.Rect(*_pt(px, 0.08, 0.18), _len(px, 0.38), _len(px, 0.32)))
    pygame.draw.ellipse(surface, wing_color, pygame.Rect(*_pt(px, 0.54, 0.18), _len(px, 0.38), _len(px, 0.32)))
    pygame.draw.ellipse(surface, (58, 134, 255), pygame.Rect(*_pt(px, 0.12, 0.5), _len(px, 0.3), _len(px, 0.3)))
    pygame.draw.ellipse(surface, (58, 134, 255), pygame.Rect(*_pt(px, 0.58, 0.5), _len(px, 0.3), _len(px, 0.3)))
    pygame.draw.line(surface, (50, 40, 30), _pt(px, 0.5, 0.25), _pt(px, 0.5, 0.75), max(2, px // 30))


EMOJI_DRAWERS = {
    "laughing": draw_laughing,
    "smiley": draw_smiley,
    "heart": draw_heart,
    "sun": draw_sun,
    "star": draw_star,
    "sad": draw_sad,
    "party": draw_party,
    "cat": draw_cat,
    "dog": draw_dog,
    "cake": draw_cake,
    "moon": draw_moon,
    "rainbow": draw_rainbow,
    "flower": draw_flower,
    "fish": draw_fish,
    "music": draw_music,
    "fire": draw_fire,
    "thumbsup": draw_thumbsup,
    "balloon": draw_balloon,
    "gift": draw_gift,
    "rocket": draw_rocket,
    "crown": draw_crown,
    "butterfly": draw_butterfly,
}

# Used for the generic "name or ordinary word" reaction (see match_trigger
# below) - every emoji except GENERIC_EXCLUDE_KEYS (config.py), which
# wouldn't make sense as a surprise reaction to someone's own name or an
# unrelated everyday word.
GENERIC_KEYS = tuple(key for key in EMOJI_DRAWERS if key not in GENERIC_EXCLUDE_KEYS)

# --------------------------------------------------------------------------
# Norwegian word -> emoji key
# --------------------------------------------------------------------------
# To add more words later: pick (or add) an emoji key above, then add a new
# "word": "key" entry below. Matching is case-insensitive and only fires
# when the word stands alone (see module docstring).
TRIGGER_WORDS = {
    "lol": "laughing",
    "haha": "laughing",
    "hihi": "laughing",
    "hehe": "laughing",
    "morsom": "laughing",
    "gøy": "laughing",
    "artig": "laughing",
    "vits": "laughing",
    "tøysete": "laughing",
    "glad": "smiley",
    "kul": "smiley",
    "fornøyd": "smiley",
    "blid": "smiley",
    "happy": "smiley",
    "hjerte": "heart",
    "elsker": "heart",
    "kjærlighet": "heart",
    "kyss": "heart",
    "klem": "heart",
    "glipp": "heart",
    "sol": "sun",
    "solskinn": "sun",
    "stjerne": "star",
    "wow": "star",
    "kjempebra": "star",
    "flott": "star",
    "supert": "star",
    "fantastisk": "star",
    "awesome": "star",
    "trist": "sad",
    "lei": "sad",
    "sur": "sad",
    "hurra": "party",
    "bursdag": "party",
    "fest": "party",
    "yes": "party",
    "juhu": "party",
    "jippi": "party",
    "feiring": "party",
    "katt": "cat",
    "kattepus": "cat",
    "kissemis": "cat",
    "hund": "dog",
    "bikkje": "dog",
    "vovvov": "dog",
    "kake": "cake",
    "bløtkake": "cake",
    "sjokoladekake": "cake",
    "måne": "moon",
    "natt": "moon",
    "regnbue": "rainbow",
    "blomst": "flower",
    "rose": "flower",
    "tulipan": "flower",
    "fisk": "fish",
    "gullfisk": "fish",
    "musikk": "music",
    "sang": "music",
    "synge": "music",
    "dans": "music",
    "danse": "music",
    "ild": "fire",
    "brann": "fire",
    "bra": "thumbsup",
    "flink": "thumbsup",
    "kjempeflink": "thumbsup",
    "topp": "thumbsup",
    "perfekt": "thumbsup",
    "ballong": "balloon",
    "gave": "gift",
    "julegave": "gift",
    "bursdagsgave": "gift",
    "pakke": "gift",
    "rakett": "rocket",
    "astronaut": "rocket",
    "verdensrommet": "rocket",
    "konge": "crown",
    "dronning": "crown",
    "prinsesse": "crown",
    "prins": "crown",
    "sommerfugl": "butterfly",
}

_WORD_CHARS = "abcdefghijklmnopqrstuvwxyzæøå"
_TRAILING_WORD_RE = re.compile("[" + _WORD_CHARS + "]+$")


def trailing_word(text):
    """Return the standalone word at the very end of `text` (the run of
    letters bounded by the start of the string or a non-letter character),
    lowercased - or None if the text doesn't end in a letter at all. Used
    both for emoji/name/word triggers here and for main.py's color-word
    detection, so "finished typing a whole word" is defined identically
    everywhere in the app."""
    m = _TRAILING_WORD_RE.search(text.lower())
    return m.group() if m else None


def match_trigger(text):
    """If `text` ends with a standalone word (see trailing_word()), decide
    what emoji reaction (if any) that word should fire:

      - A specific, hand-picked TRIGGER_WORDS entry always fires - these are
        deliberately chosen to feel special every single time.
      - A recognized name (vocab.NAMES) fires a *random* generic emoji
        (see GENERIC_KEYS) most of the time (NAME_FIRE_CHANCE).
      - A recognized everyday word (vocab.WORDS) also fires a random generic
        emoji, but somewhat less often (WORD_FIRE_CHANCE), since ordinary
        words come up far more often than names and firing every single time
        would be overwhelming for a young child to watch.
      - Anything else (gibberish, a word not in either list) -> None.

    Returns an emoji key, or None. Matching is case-insensitive, so this
    works regardless of whether caps mode is on."""
    word = trailing_word(text)
    if word is None:
        return None

    key = TRIGGER_WORDS.get(word)
    if key is not None:
        return key

    if word in vocab.NAMES:
        return random.choice(GENERIC_KEYS) if random.random() < NAME_FIRE_CHANCE else None

    if word in vocab.WORDS:
        return random.choice(GENERIC_KEYS) if random.random() < WORD_FIRE_CHANCE else None

    return None


# --------------------------------------------------------------------------
# Effects
# --------------------------------------------------------------------------

class _EmojiFrameCache:
    """Pre-renders each emoji once per shape, then produces a handful of
    cheap pre-scaled copies per screen size so effects never need to call
    smoothscale on every single frame - important for staying smooth on a
    Raspberry Pi 1 / Zero."""

    def __init__(self):
        self._base_surfaces = {}   # key -> BASE_EMOJI_PX square surface
        self._scaled = {}          # (key, screen_w, screen_h) -> {size_px: surface}

    def _base(self, key):
        surf = self._base_surfaces.get(key)
        if surf is None:
            surf = pygame.Surface((BASE_EMOJI_PX, BASE_EMOJI_PX), pygame.SRCALPHA)
            EMOJI_DRAWERS[key](surf, BASE_EMOJI_PX)
            self._base_surfaces[key] = surf
        return surf

    def get(self, key, size_px, screen_w, screen_h):
        """Return a surface for `key` at (approximately) `size_px`, reusing
        the nearest pre-computed step for this screen size."""
        cache_key = (key, screen_w, screen_h)
        steps = self._scaled.get(cache_key)
        if steps is None:
            max_dim = max(ZOOM_MIN_SIZE_PX + 1, int(min(screen_w, screen_h) * ZOOM_MAX_SIZE_FRACTION))
            sizes = [
                int(ZOOM_MIN_SIZE_PX + (max_dim - ZOOM_MIN_SIZE_PX) * (i / (SCALE_STEPS - 1)))
                for i in range(SCALE_STEPS)
            ]
            base = self._base(key)
            steps = [(s, pygame.transform.smoothscale(base, (s, s))) for s in sizes]
            self._scaled[cache_key] = steps

        best = min(steps, key=lambda pair: abs(pair[0] - size_px))
        return best[1]

    def clear(self):
        """Call when the screen is resized - cached scaled frames are sized
        for the old resolution and need regenerating."""
        self._scaled.clear()


class _ZoomEffect:
    """The emoji appears at `origin` and scales up until it (roughly) fills
    the screen, fading out near the end."""

    def __init__(self, key, origin, screen_w, screen_h):
        self.key = key
        self.origin = origin
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.age = 0.0
        self.done = False

    def update(self, dt):
        self.age += dt
        if self.age >= ZOOM_DURATION_SECONDS:
            self.done = True

    def draw(self, screen, cache):
        progress = min(1.0, self.age / ZOOM_DURATION_SECONDS)
        max_dim = int(min(self.screen_w, self.screen_h) * ZOOM_MAX_SIZE_FRACTION)
        size = int(ZOOM_MIN_SIZE_PX + (max_dim - ZOOM_MIN_SIZE_PX) * progress)
        surf = cache.get(self.key, size, self.screen_w, self.screen_h)

        if progress >= ZOOM_FADE_START_FRACTION:
            fade_progress = (progress - ZOOM_FADE_START_FRACTION) / (1 - ZOOM_FADE_START_FRACTION)
            alpha = max(0, int(255 * (1 - fade_progress)))
        else:
            alpha = 255

        # Blend the effect's center from the word's position towards the
        # screen center as it grows, so it reads as "zooming out" rather
        # than just growing lopsidedly off one side of the screen.
        cx = self.origin[0] + (self.screen_w / 2 - self.origin[0]) * progress
        cy = self.origin[1] + (self.screen_h / 2 - self.origin[1]) * progress

        frame = surf.copy()
        frame.set_alpha(alpha)
        rect = frame.get_rect(center=(int(cx), int(cy)))
        screen.blit(frame, rect)


class _RiseBubble:
    __slots__ = ("x0", "phase", "speed", "wobble_seed")

    def __init__(self, x0, phase, speed, wobble_seed):
        self.x0 = x0
        self.phase = phase       # 0..1, how far through its own trip it starts
        self.speed = speed       # relative speed multiplier
        self.wobble_seed = wobble_seed


class _RiseEffect:
    """A cluster of small emoji drift upward from the bottom of the screen
    and fade out near the top - like a chat reaction burst."""

    def __init__(self, key, screen_w, screen_h):
        self.key = key
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.age = 0.0
        self.done = False
        rng = random.Random()
        margin = screen_w * 0.1
        self.bubbles = [
            _RiseBubble(
                x0=rng.uniform(margin, screen_w - margin),
                phase=rng.uniform(0, 0.4),
                speed=rng.uniform(0.85, 1.15),
                wobble_seed=rng.uniform(0, 6.28),
            )
            for _ in range(RISE_BUBBLE_COUNT)
        ]

    def update(self, dt):
        self.age += dt
        if self.age >= RISE_DURATION_SECONDS * 1.4:
            self.done = True

    def draw(self, screen, cache):
        import math
        size = int(min(self.screen_w, self.screen_h) * RISE_BUBBLE_SIZE_FRACTION)
        surf = cache.get(self.key, size, self.screen_w, self.screen_h)

        for bubble in self.bubbles:
            t = (self.age * bubble.speed) / RISE_DURATION_SECONDS + bubble.phase
            if t < 0 or t > 1:
                continue
            y = self.screen_h * (1 - t) - size * 0.5
            wobble = math.sin(t * 6.0 + bubble.wobble_seed) * RISE_HORIZONTAL_DRIFT_PX
            x = bubble.x0 + wobble

            if t >= RISE_FADE_START_FRACTION:
                fade_progress = (t - RISE_FADE_START_FRACTION) / (1 - RISE_FADE_START_FRACTION)
                alpha = max(0, int(255 * (1 - fade_progress)))
            else:
                alpha = 255

            frame = surf.copy()
            frame.set_alpha(alpha)
            rect = frame.get_rect(center=(int(x), int(y)))
            screen.blit(frame, rect)


class EmojiEffectManager:
    """Owns the frame cache and the list of currently-playing effects.
    Call trigger() when a word is completed, update(dt) once per frame, and
    draw(screen) once per frame after the main text has been drawn."""

    def __init__(self):
        self._cache = _EmojiFrameCache()
        self._effects = []

    def trigger(self, key, origin, screen_w, screen_h):
        if key not in EMOJI_DRAWERS:
            return
        if len(self._effects) >= MAX_ACTIVE_EFFECTS:
            return
        if random.random() < 0.5:
            self._effects.append(_ZoomEffect(key, origin, screen_w, screen_h))
        else:
            self._effects.append(_RiseEffect(key, screen_w, screen_h))

    def trigger_milestone(self, screen_w, screen_h):
        """A small in-progress "wow!" encouragement - a single star rising
        from the bottom-center of the screen. Bypasses MAX_ACTIVE_EFFECTS
        (but only adds one effect, so it stays modest) so it's never
        silently swallowed by whatever word-reaction effects happen to be
        playing at the same time."""
        self._effects.append(_RiseEffect("star", screen_w, screen_h))

    def trigger_celebration(self, screen_w, screen_h):
        """The big payoff for finishing the whole alphabet in order: several
        rise-bursts of stars/hearts/confetti layered together, deliberately
        bypassing MAX_ACTIVE_EFFECTS since this is a rare, special moment
        that should feel bigger than an ordinary word reaction."""
        for key in CELEBRATION_KEYS:
            self._effects.append(_RiseEffect(key, screen_w, screen_h))

    def update(self, dt):
        for effect in self._effects:
            effect.update(dt)
        self._effects = [e for e in self._effects if not e.done]

    def draw(self, screen):
        for effect in self._effects:
            effect.draw(screen, self._cache)

    def handle_resize(self):
        """Call after the screen size changes (test-mode window resize) -
        cached pre-scaled frames are sized for the old resolution."""
        self._cache.clear()
