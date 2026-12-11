"""
Names and common words for generic emoji reactions
=====================================================
Two offline word lists used by emoji.py to fire a *random generic* emoji
(a star, heart, sun, ...) when the child types something that isn't one of
the specific, hand-picked TRIGGER_WORDS in emoji.py, but is still a real
name or a real Norwegian word:

 - NAMES: first names - Norwegian, plus common Muslim/Arabic/Somali/
   Pakistani/Kurdish/Turkish names and English names, covering the kind of
   name mix you'd actually hear called out in a Groruddalen schoolyard, so
   a child typing their own name or a friend's name gets a nice reaction.
 - WORDS: everyday Norwegian vocabulary a small child would plausibly type
   (animals, food, family, nature, feelings, common verbs and adjectives,
   numbers-as-words, days, months, ...).

Honesty check on "ALL Norwegian words": there is no real offline Norwegian
dictionary/frequency list available to build this from in this project (no
internet access to fetch one, and no system dictionary like hunspell-no was
available to pull from either) - so WORDS is a carefully hand-picked list of
a few hundred common, everyday words, not a true ~50,000-word dictionary.
It's a solid, honest best effort within that constraint, not "all" words.

Want broader coverage? You don't need to touch any code:
 - Add more entries directly to NAMES / WORDS below, one per line, lowercase
   only, using just the letters on the kid's keyboard (a-z, æ, ø, å) - no
   other accents, since those characters can't even be typed on this app's
   restricted keyboard anyway (see ALLOWED_CHARS in main.py).
 - OR drop a plain text file named `extra_words.txt` next to this file (one
   word per line) - it's loaded automatically and merged into WORDS at
   startup if present. This is the easy way to go much bigger: on a Mac
   with internet access you can get a real, large Norwegian word list
   (e.g. via `brew install hunspell` plus a Norwegian Bokmål hunspell
   dictionary, then dump it to one-word-per-line text) and just drop the
   result in here - no code changes needed.

Both are used as plain Python sets, so lookups are a single fast hash check
per keystroke - this stays cheap even on a Raspberry Pi 1/Zero regardless of
how big the lists grow.
"""

import os

# --------------------------------------------------------------------------
# Names
# --------------------------------------------------------------------------

_NAMES_NORWEGIAN = """
jonas noah oskar emil isak mathias lucas william henrik magnus elias aksel
herman tobias sander kristian martin jakob markus andreas simon daniel
fredrik nikolai oliver odin leo felix theodor vetle sigurd harald olav
bjørn erik lars ole per knut arne geir rune tom stian thomas kevin kjell
svein jan petter morten espen trond frode vegard håkon halvor sivert alfred
johannes gabriel kasper benjamin arvid gunnar reidar leif asbjørn torbjørn
ivar jarle roger stein terje tore øyvind
emma nora sofie olivia ella maja sara emilie ingrid thea linnea frida hedda
alma tuva live marie anna amalie leah selma mathilde astrid agnes signe
vilde ida victoria julie mia tiril kaja elise silje camilla kristin hanne
marte siri marianne kari anne liv randi gerd solveig berit turid wenche
grete tone bodil inger helene karoline synne ragnhild unni else gro bente
heidi hilde
kim robin
"""

_NAMES_MUSLIM_ARABIC_SOMALI_PAKISTANI_KURDISH_TURKISH = """
mohammed mohamed muhammad ali ahmed ahmad omar hassan hussein hussain yusuf
youssef ibrahim bilal tariq imran zain adam khalid rashid said faisal abdi
abdirahman abdullahi abdullah yasin samir karim nasir farid hamid jamal
rayan zakaria idris suleiman usman hamza anas mustafa taha ismail haroon
shahid asad iqbal arslan haris danish umar junaid kamal mehmet serhat baran
emre berkay burak can
fatima aisha ayesha amina maryam zainab hodan khadija sumaya leyla leila
sana zahra nasra ikram iman yasmin halima rukhsana shazia sadia nadia
samira rania hafsa safiya asma noor nour hiba dunia mariam farah rahma
sahra ifrah deeqa munira ayse dilan rojin zilan elif zeynep ebru
"""

_NAMES_ENGLISH = """
james john william michael daniel david thomas george jack harry jacob
ryan charlotte amelia isabella grace chloe ethan lily sophie hannah megan
"""

_NAMES_OTHER_GRORUDDALEN = """
kumar priya anitha vijay kavi niranjan thushara
minh linh hoa phuong duc mai
piotr kasia pawel magda tomasz
yonas semhar abel meron dawit
jose mark
"""

NAMES = frozenset(
    (_NAMES_NORWEGIAN
     + _NAMES_MUSLIM_ARABIC_SOMALI_PAKISTANI_KURDISH_TURKISH
     + _NAMES_ENGLISH
     + _NAMES_OTHER_GRORUDDALEN).split()
)

# --------------------------------------------------------------------------
# Common Norwegian words
# --------------------------------------------------------------------------

_WORDS_FAMILY = """
mamma pappa mor far bror søster bestemor bestefar onkel tante fetter
kusine baby barn familie venn venninne
"""

_WORDS_ANIMALS = """
hund katt fugl ku hest sau gris høne kylling and gås bjørn ulv rev elg
hjort kanin mus rotte slange frosk bie sommerfugl edderkopp maur fisk hai
hval delfin pingvin løve tiger elefant apekatt sebra giraff krokodille
skilpadde hamster marsvin ugle ørn måke kråke spurv due reinsdyr
"""

_WORDS_FOOD = """
brød melk ost egg smør syltetøy pannekake vaffel pizza pasta ris poteter
gulrot tomat agurk salat eple pære banan appelsin jordbær bringebær
blåbær drue vannmelon sjokolade is kake kjeks saft juice vann suppe kjøtt
kylling pølse honning grøt yoghurt drops karamell lakris popcorn
"""

_WORDS_BODY = """
hode hår øye øre nese munn tann tunge hals skulder arm hånd finger mage
rygg bein fot tå hjerte
"""

_WORDS_CLOTHING = """
genser bukse skjorte jakke lue skjerf votter sko sokker kjole regntøy
"""

_WORDS_HOUSEHOLD = """
hus rom kjøkken stue bad seng bord stol lampe dør vindu trapp tak gulv
kommode skap gardin pute pledd dyne
"""

_WORDS_NATURE = """
sol måne stjerne himmel sky regn snø vind torden lyn regnbue skog tre
blomst gress fjell hav sjø elv innsjø strand sand stein is kaldt varmt
vår sommer høst vinter foss dal øy ørken jungel
"""

_WORDS_VEHICLES = """
bil buss tog fly båt sykkel traktor brannbil politibil ambulanse
"""

_WORDS_SCHOOL_TOYS = """
skole bok blyant viskelær saks lim ball dukke bamse kloss puslespill
tegne male synge danse leke tusj fargeblyant globus kart
"""

_WORDS_FEELINGS_ADJECTIVES = """
glad trist sint redd trøtt sulten tørst snill slem flink modig sterk rask
sakte stor liten høy lav varm kald myk hard pen stygg morsom kjedelig
nysgjerrig stolt sjalu forvirret rolig vill gal klok dum ærlig
"""

_WORDS_VERBS = """
spise drikke sove leke løpe hoppe synge danse lese skrive tegne male bygge
rydde vaske klemme le gråte rope hviske gå sitte stå ligge svømme klatre
sykle kjøre ro padle ake ski
"""

_WORDS_NUMBERS_DAYS_MONTHS = """
en to tre fire fem seks sju åtte ni ti elleve tolv
mandag tirsdag onsdag torsdag fredag lørdag søndag
januar februar mars april mai juni juli august september oktober november
desember
"""

_WORDS_GREETINGS = """
hei hallo takk unnskyld beklager velkommen farvel
"""

_BUILTIN_WORDS = frozenset(
    (_WORDS_FAMILY + _WORDS_ANIMALS + _WORDS_FOOD + _WORDS_BODY
     + _WORDS_CLOTHING + _WORDS_HOUSEHOLD + _WORDS_NATURE + _WORDS_VEHICLES
     + _WORDS_SCHOOL_TOYS + _WORDS_FEELINGS_ADJECTIVES + _WORDS_VERBS
     + _WORDS_NUMBERS_DAYS_MONTHS + _WORDS_GREETINGS).split()
)


def _load_extra_words():
    """Optional user-supplied word list: a plain text file named
    extra_words.txt next to this module, one word per line. Silently
    returns an empty set if the file doesn't exist (the normal case) or
    can't be read, so this is always safe to call."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra_words.txt")
    if not os.path.exists(path):
        return frozenset()
    words = set()
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                w = line.strip().lower()
                if w:
                    words.add(w)
    except OSError:
        return frozenset()
    return frozenset(words)


WORDS = _BUILTIN_WORDS | _load_extra_words()
