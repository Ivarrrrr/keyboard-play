#!/usr/bin/env python3
"""
Kids Letter Computer (web version) - server
==============================================
This is deliberately as small as possible: the whole app runs client-side
in app.js/emoji.js/alphabet_game.js (all state lives in the browser tab,
nothing is persisted or shared between sessions) - this file's only job is
to serve index.html and the static/ assets (config.js, words.js,
extra_words.txt, the game scripts, and style.css) to a browser.

Try it anywhere, no Raspberry Pi needed:

    python3 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python3 app.py
    # open http://localhost:8090 in a browser, click "Trykk her for å
    # starte"

See README.md for:
  - deploying this as a dedicated full-screen kiosk on a Raspberry Pi 2
    (the recommended way to run it unattended for a child), and
  - the alternative of embedding it as a URL inside an existing kiosk-rpi
    deployment, including why its periodic iframe-refresh isn't a great
    fit for this particular app (it would reset in-progress typing/the
    alphabet game every refresh) unless the refresh interval is set very
    long.
"""
import os

from flask import Flask, render_template

app = Flask(__name__)


# Same reasoning as kiosk-rpi/app.py: this runs on a single local
# device, not behind a CDN or any real traffic, so there's no reason to
# let the browser cache index.html/the static assets at all. Without
# this, editing a .js/.css file and reloading the page can silently keep
# serving the *old* cached copy.
@app.after_request
def _no_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    # debug=False on purpose - this runs unattended on a kiosk; on a
    # Mac/laptop for testing it's still perfectly fine to hit with a
    # browser.
    app.run(host="0.0.0.0", port=int(os.environ.get("KIDS_COMPUTER_PORT", 8090)), debug=False)
