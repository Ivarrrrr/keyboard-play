# Kids Letter Computer (nettversjon)

En "datamaskin" for en 4-åring: tastatur + skjerm, ingenting annet. Fullskjerm,
ingen mus, ingen menyer, ingen fil-tilgang - bare store bokstaver/tall som
dukker opp mens man skriver, enkel hoderegning, og et par overraskelser.

```
HEI VERDEN
3+4=7
GLAD
```

Dette er en **nettapp** (HTML/Canvas/JavaScript) - en ren omskriving av et
tidligere pygame-basert prosjekt ment for en Raspberry Pi 1 Model B+. Den
Pi-en viste seg å ha en driver-inkompatibilitet (`vc4-kms-v3d`/`vc4-fkms-v3d`)
som gjorde skjermbildet usynlig uansett hva vi prøvde - se
`legacy-pi1-pygame/README.md` for hele historien. I stedet for å fortsette å
kjempe mot den ene maskinvaren, er appen nå skrevet om til en vanlig nettside:
den kjører i hvilken som helst nettleser, på hvilken som helst maskin
(Raspberry Pi 2 inkludert), og kan i tillegg åpnes direkte som en URL av et
barn på en hvilken som helst PC/nettbrett hvis man vil det.

## Slik oppfører den seg

(Uendret fra den opprinnelige pygame-versjonen - bare *hvordan* den tegnes og
leser tastatur er nytt.)

- Hver bokstav/tall/operator-tast som trykkes vises umiddelbart, stor,
  venstrejustert, og vokser til høyre etter hvert som man skriver.
- Opptil 3 linjer er synlige om gangen (eldre linjer ruller av toppen).
- Bokstaver er **STORE** som standard. `Shift` er en **bryter** (ikke
  hold-nede) - trykk en gang for å bytte til små bokstaver.
- Linjen som skrives blir skannet for enkel hoderegning ("2+5" osv.) hvor som
  helst i teksten. Etter noen sekunders pause uten å skrive, kommenteres
  funnet matematikk med svaret (f.eks. "3+3" -> "3+3=6").
- Å skrive visse morsomme norske ord (se `static/emoji.js`) gir en håndtegnet
  emoji-animasjon umiddelbart. Å skrive et gjenkjent navn eller vanlig ord
  (se `static/words.js`) gir av og til en tilfeldig emoji-reaksjon også.
- `Enter` låser linjen til historikken og gir et lite "hopp" som viser at en
  linje ble avsluttet. `Enter` to ganger på tom linje tømmer skjermen.
- Bakgrunnsfargen skifter sakte av seg selv. Å skrive et fargeord ("rød",
  "blå", "grønn" ...) setter bakgrunnen til akkurat den fargen i ett minutt.
- Et stille bakgrunnsspill sjekker om barnet skriver det norske alfabetet i
  rekkefølge (A-Å, inkludert Æ, Ø, Å) gjennom all skriving - linjer, tall,
  pauser og emoji-ord inkludert. En liten "wow!"-stjerne dukker opp hver 5.
  riktige bokstav, og å fullføre alle 29 gir en stor feiring (stjerner,
  hjerter, konfetti, og et regnbue-bakgrunnssveip).

## Prøv det lokalt

Ingen Raspberry Pi nødvendig - dette er bare en vanlig nettside:

```bash
cd web
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Åpne <http://localhost:8090> i en nettleser, trykk "Trykk her for å starte"
(eller bare en tast) - den går i fullskjerm og du kan begynne å skrive.

Minste mulig server: `app.py` gjør ingenting annet enn å servere
`templates/index.html` og `static/`-filene uten mellomlagring. All logikk og
all tilstand (historikk, alfabet-fremgang, bakgrunnsfarge) lever bare i
nettleser-fanen - ingenting lagres på disk eller deles mellom økter.

## Filstruktur

```
web/
  app.py              - minimal Flask-server (serverer index.html + static/)
  requirements.txt
  templates/
    index.html         - siden: <canvas>, "trykk for å starte"-skjerm, script-tagger
  static/
    config.js           - alle innstillbare verdier (farger, tider, terskler)
    words.js             - navn/ord-lister for generiske emoji-reaksjoner
    extra_words.txt      - valgfri ordliste man kan legge ord i uten å røre kode
    alphabet_game.js     - alfabet-i-rekkefølge-sporing
    emoji.js             - håndtegnede emoji (Canvas) + zoom/rise-animasjoner
    app.js               - hovedlogikk: tekstvisning, matte, tastatur, bakgrunn
    style.css            - siderammen rundt selve canvas-et
```

Vil du justere noe (bakgrunnsfarger, hvor lenge en fargeord-overstyring
varer, hvor mange emoji-effekter som kan kjøre samtidig, osv.) - alt sånt bor
i `static/config.js`, akkurat som `config.py` gjorde i pygame-versjonen.

### Ordbok og navn (store lister)

Ved oppstart lastes også to store lister (se `loadExtraWords()` i `words.js`):

- `static/dictionary_no.txt` - ca. 179 000 norske bokmålsord (grunnformer, pluss
  bøyningsformer av korte ord som "katten", "hundene", "løp").
- `static/names_no.txt` - ca. 2 100 norske fornavn (hyphen fjernet, så
  "Anne-Marie" blir "annemarie").

Kilder:

- Ordbok: [Norsk ordbank (bokmål 2005)](https://www.nb.no/sprakbanken/ressurskatalog/en/oai-nb-no-sbr-5/),
  Språkbanken, Nasjonalbiblioteket, lisens
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Filtrert og
  sammenstilt for dette prosjektet.
- Navn: [SSB tabell 10501](https://www.ssb.no/statbank/table/10501) (personer
  etter fornavn, alle navn brukt av minst 200 personer i et av årene
  2013-2025). SSB publiserer ikke sjeldnere navn.

### Bilde-emoji (ca. 860 stk.)

Utover de 22 håndtegnede emojiene finnes et stort sett ekte emoji-bilder i
`static/emoji/<kodepunkt>.png`, med `static/emoji_words.json` som kobler norske
ord til dem ("hest" gir hest, "pizza" gir pizza, "bil" gir en tilfeldig bil
osv. - ca. 2 000 ord). Tilfeldige reaksjoner på navn og vanlige ord trekker
mest fra dette settet også. Bildene lastes først når de trengs; mangler
filene, brukes bare de håndtegnede.

Settet er valgt ut for en 4-åring (ingen alkohol, våpen, røyking, religiøse
bygninger, osv.) og bygges på nytt med `python3 -I tools/build_emoji.py --out
web/static` (husk å kopiere resultatet til `deploy-ekseth/static/`).

Kilder:

- Bilder: [Noto Emoji](https://github.com/googlefonts/noto-emoji), Google,
  [Apache License 2.0](https://github.com/googlefonts/noto-emoji/blob/main/LICENSE).
- Norske emoji-navn og nøkkelord: [Unicode CLDR](https://github.com/unicode-org/cldr)
  (`annotations/no.xml`), © Unicode, Inc., under
  [Unicode License v3](https://www.unicode.org/license.txt).
- Emoji-grupper: [Unicode emoji-test.txt](https://unicode.org/Public/emoji/latest/emoji-test.txt).

### Legge til flere ord

Dropp flere ord (ett per linje) i `static/extra_words.txt` - ingen kode må
endres. Disse blir hentet og lagt til ordlisten når siden laster, akkurat som
`extra_words.txt` fungerte i pygame-versjonen.

## Kjøre det på en Raspberry Pi (anbefalt: dedikert kiosk)

Den enkleste og mest robuste måten å kjøre dette skjermfylt og uten tilsyn på
en Raspberry Pi, er å gjenbruke akkurat samme oppsettsmønster som
`../kiosk-rpi/` (samme målmaskinvare: en **Raspberry Pi 2 Model B v1.1**) -
dedikert lav-privilegert bruker, X11 via `xinit` (ikke Wayland/labwc), og en
Chromium-prosess startet av systemd pekt rett på denne appens egen URL. Se
`../kiosk-rpi/README.md` for de fulle, detaljerte stegene (OS-flashing,
pakkeinstallering, brukeropprettelse, systemd-tjenester, ytelsestuning for en
Pi 2) - de er identiske her, med to forskjeller:

1. **Ikke bruk kiosk-rpi sin meny/iframe/oppdaterings-wrapper** for denne
   appen. Pek Chromium **direkte** på `http://localhost:8090/` i stedet for
   kiosk-rpi sin `http://localhost:8080/` meny-URL. Grunnen: kiosk-rpi sin
   iframe lastes på nytt fra bunnen av med jevne mellomrom (det er poenget
   med den, for en infoskjerm) - men det ville nullstille barnets
   skriveøkt, alfabet-fremgang og alt annet midt i lek. Denne appen er ment
   å kjøre kontinuerlig uten å bli lastet på nytt.
2. Kjør `web/app.py` (denne appens egen minimale server) som
   `kiosk-app.service` i stedet for kiosk-rpi sin `app.py` - samme
   systemd-oppskrift, bare pekt på denne mappen og denne `app.py`-filen.

### Alternativ: som én URL inni en eksisterende kiosk-rpi-meny

Hvis du allerede har en `kiosk-rpi`-skjerm oppe og bare vil kunne *bytte til*
denne appen innimellom (sammen med andre sider), fungerer det helt fint å
skrive inn `http://<kids-computer-ip>:8090/` i kiosk-rpi sitt URL-felt - men
sett oppdateringsraten til den lengste (**30 min**), siden hver "oppdatering"
der nullstiller denne appens tilstand slik beskrevet over. Dette passer best
som en leilighetsvis/sekundær bruksmåte, ikke som den daglige, kontinuerlige
måten et barn faktisk leker med appen på.

## Testet så langt

- All logikk (matte-parsing, fargeord, alfabet-spillet, emoji-trigger-ord,
  alle 22 håndtegnede emoji-tegnefunksjoner) er verifisert med Node.js mot
  de nøyaktige forventede resultatene fra den opprinnelige Python-koden.
- Visuell rendering (tekst, bakgrunnsfarge, emoji-ansikter, zoom/rise-
  animasjoner) er verifisert med skjermbilder av en test-side som kjører
  hele appen i en ekte nettleser-rendering-motor.
- **Ikke** testet: faktisk kjøring i Chromium på ekte Raspberry Pi 2-
  maskinvare, eller ekte tastatur-/skjermoppsett på stedet. Ytelsen bør være
  trygt god nok (Canvas 2D-tegning av noen linjer tekst og noen få små
  emoji-animasjoner er mye lettere enn pygame sin programvare-fontrendering
  var på en original Pi 1), men bør bekreftes på den faktiske Pi 2-en før
  den settes i daglig bruk.

## `legacy-pi1-pygame/`

Den opprinnelige pygame-baserte versjonen (bygget for en Raspberry Pi 1
Model B+) ligger fortsatt i `legacy-pi1-pygame/` som historisk referanse -
blant annet den grundige diagnostiseringen av DRM/KMS-inkompatibiliteten på
den maskinvaren, og `/dev/fb0`+evdev-omveien som ble bygget for å omgå den.
Ingenting der trenger å kjøres eller vedlikeholdes videre.
