# Booth Queue Sprint

A 45-second browser game about staffing an esports event booth. Route twelve fictional visitors to the requested stations, or hold when capacity is zero or unverified. A callback after each round awards the longest-waiting eligible visitor, not simply the oldest request in the queue.

## Play
Open `dist/index.html` in a modern browser. No API keys, accounts, network calls or third-party assets. Choose English or Vietnamese; start a 45-second sprint or practice without a timer. Click or tap the choices. In routing, keys 1–3 select a station and 4 holds; during callbacks, use the displayed number or 0 to call no one.

## Judge walkthrough
Start a timed run, make at least one Hold and one callback, and finish to see the score and decision trail. Choose **Play again**. The next player starts on Round 1, Visitor 1, score 0, with a fresh timer and no carry-over guests. Only the local high score is retained. This reset was checked on the public game with a first run leaving four waiting visitors, then a second run with an empty callback queue.

## JetBrains workflow
PyCharm Community 2025.2.5 inspected the Python scenario compiler and tests with the included project inspection profile. The compiler builds the single-file site from validated capacity scenarios; five standard-library tests cover callback order, unavailable capacity, the generated artifact, and reference scores. No paid JetBrains features, JetBrains Air, GRID data, or backend are required.

## Build from source
Requires Python 3.10 or newer, with no third-party dependencies.

```sh
python -m unittest discover -s tests -v
python build_game.py
```

The builder verifies the input format and required coverage, computes an independent reference result, then embeds the validated history in a single portable browser file. The reference run has callbacks 02, 06, 04; the score is 1,500. Return callers only to the station they requested. The local high score is optional and never sent anywhere.

Core authoring may be inspected in `build_game.py`, `scenarios.json`, and `game.template.html`. Automated checks are in `tests/`. License: MIT.
