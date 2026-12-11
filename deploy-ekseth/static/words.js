/*
 * Names and common words for generic emoji reactions (web version)
 * =====================================================================
 * Direct port of vocab.py. See that file's docstring for the full
 * rationale - the short version: NAMES is a broad, diverse first-name list
 * (Norwegian, Muslim/Arabic/Somali/Pakistani/Kurdish/Turkish, English, and
 * other names common in a neighborhood like Groruddalen), WORDS is a large
 * hand-picked list of everyday Norwegian words - not a true dictionary,
 * just an honest best effort.
 *
 * extra_words.txt (same file the Python version reads) is still the easy,
 * no-code-change way to add more words - it's fetched once at startup (see
 * loadExtraWords()) from static/extra_words.txt (relative to the page -
 * see index.html's comment on why paths here are relative, not absolute)
 * and merged into WORDS.
 */

const _NAMES_NORWEGIAN = `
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
`;

const _NAMES_MUSLIM_ARABIC_SOMALI_PAKISTANI_KURDISH_TURKISH = `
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
`;

const _NAMES_ENGLISH = `
james john william michael daniel david thomas george jack harry jacob
ryan charlotte amelia isabella grace chloe ethan lily sophie hannah megan
`;

const _NAMES_OTHER_GRORUDDALEN = `
kumar priya anitha vijay kavi niranjan thushara
minh linh hoa phuong duc mai
piotr kasia pawel magda tomasz
yonas semhar abel meron dawit
jose mark
`;

function _splitWords(text) {
  return text.split(/\s+/).filter((w) => w.length > 0);
}

const NAMES = new Set([
  ..._splitWords(_NAMES_NORWEGIAN),
  ..._splitWords(_NAMES_MUSLIM_ARABIC_SOMALI_PAKISTANI_KURDISH_TURKISH),
  ..._splitWords(_NAMES_ENGLISH),
  ..._splitWords(_NAMES_OTHER_GRORUDDALEN),
]);

const _WORDS_FAMILY = `
mamma pappa mor far bror søster bestemor bestefar onkel tante fetter
kusine baby barn familie venn venninne
`;

const _WORDS_ANIMALS = `
hund katt fugl ku hest sau gris høne kylling and gås bjørn ulv rev elg
hjort kanin mus rotte slange frosk bie sommerfugl edderkopp maur fisk hai
hval delfin pingvin løve tiger elefant apekatt sebra giraff krokodille
skilpadde hamster marsvin ugle ørn måke kråke spurv due reinsdyr
`;

const _WORDS_FOOD = `
brød melk ost egg smør syltetøy pannekake vaffel pizza pasta ris poteter
gulrot tomat agurk salat eple pære banan appelsin jordbær bringebær
blåbær drue vannmelon sjokolade is kake kjeks saft juice vann suppe kjøtt
kylling pølse honning grøt yoghurt drops karamell lakris popcorn
`;

const _WORDS_BODY = `
hode hår øye øre nese munn tann tunge hals skulder arm hånd finger mage
rygg bein fot tå hjerte
`;

const _WORDS_CLOTHING = `
genser bukse skjorte jakke lue skjerf votter sko sokker kjole regntøy
`;

const _WORDS_HOUSEHOLD = `
hus rom kjøkken stue bad seng bord stol lampe dør vindu trapp tak gulv
kommode skap gardin pute pledd dyne
`;

const _WORDS_NATURE = `
sol måne stjerne himmel sky regn snø vind torden lyn regnbue skog tre
blomst gress fjell hav sjø elv innsjø strand sand stein is kaldt varmt
vår sommer høst vinter foss dal øy ørken jungel
`;

const _WORDS_VEHICLES = `
bil buss tog fly båt sykkel traktor brannbil politibil ambulanse
`;

const _WORDS_SCHOOL_TOYS = `
skole bok blyant viskelær saks lim ball dukke bamse kloss puslespill
tegne male synge danse leke tusj fargeblyant globus kart
`;

const _WORDS_FEELINGS_ADJECTIVES = `
glad trist sint redd trøtt sulten tørst snill slem flink modig sterk rask
sakte stor liten høy lav varm kald myk hard pen stygg morsom kjedelig
nysgjerrig stolt sjalu forvirret rolig vill gal klok dum ærlig
`;

const _WORDS_VERBS = `
spise drikke sove leke løpe hoppe synge danse lese skrive tegne male bygge
rydde vaske klemme le gråte rope hviske gå sitte stå ligge svømme klatre
sykle kjøre ro padle ake ski
`;

const _WORDS_NUMBERS_DAYS_MONTHS = `
en to tre fire fem seks sju åtte ni ti elleve tolv
mandag tirsdag onsdag torsdag fredag lørdag søndag
januar februar mars april mai juni juli august september oktober november
desember
`;

const _WORDS_GREETINGS = `
hei hallo takk unnskyld beklager velkommen farvel
`;

const WORDS = new Set([
  ..._splitWords(_WORDS_FAMILY),
  ..._splitWords(_WORDS_ANIMALS),
  ..._splitWords(_WORDS_FOOD),
  ..._splitWords(_WORDS_BODY),
  ..._splitWords(_WORDS_CLOTHING),
  ..._splitWords(_WORDS_HOUSEHOLD),
  ..._splitWords(_WORDS_NATURE),
  ..._splitWords(_WORDS_VEHICLES),
  ..._splitWords(_WORDS_SCHOOL_TOYS),
  ..._splitWords(_WORDS_FEELINGS_ADJECTIVES),
  ..._splitWords(_WORDS_VERBS),
  ..._splitWords(_WORDS_NUMBERS_DAYS_MONTHS),
  ..._splitWords(_WORDS_GREETINGS),
]);

/**
 * Fetch a text file (one entry per line) and add every line, lowercased,
 * to `target` in place. Never throws - a missing/broken file just means
 * fewer words, never a crashed or hung startup.
 */
async function _loadListInto(url, target) {
  try {
    const res = await fetch(url, { cache: "force-cache" });
    if (!res.ok) return;
    const text = await res.text();
    for (const line of text.split("\n")) {
      const w = line.trim().toLowerCase();
      if (w) target.add(w);
    }
  } catch (err) {
    console.warn("kids-letter-computer: could not load " + url, err);
  }
}

/**
 * Load the optional word lists and merge them in place:
 *   - extra_words.txt   hand-maintained extras (no-code way to add words)
 *   - dictionary_no.txt Norwegian Bokmål dictionary (~180k words), generated
 *                       from Norsk ordbank (Språkbanken, Nasjonalbiblioteket,
 *                       CC BY 4.0) - base forms plus inflections of short words
 *   - names_no.txt      Norwegian first names, from SSB table 10501 (Personer,
 *                       etter jente- eller guttenavn; names borne by 200+
 *                       people in any year 2013-2025), hyphens removed
 * Names win over words (NAMES is checked first in emoji.js).
 */
async function loadExtraWords() {
  await Promise.all([
    _loadListInto("static/extra_words.txt", WORDS),
    _loadListInto("static/dictionary_no.txt", WORDS),
    _loadListInto("static/names_no.txt", NAMES),
  ]);
}
