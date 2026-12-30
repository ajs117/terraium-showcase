# Terraium showcase

Earth, just as nature made it. Pictures and a film from Terraium, a world worked out from physics.

**See it: https://ajs117.github.io/Terraium/**

`site/` is the whole page: plain HTML and CSS, nothing to build. Look at it locally with `npm start` (http://localhost:8080).

## Deploy

```sh
npm run deploy   # replace Terraium/ in ajs117.github.io with site/ and push
```

To make every push to `main` deploy by itself, add a repository secret `PAGES_DEPLOY_TOKEN`: a fine-grained token with *Contents: read and write* on `ajs117.github.io` only. Without the secret the workflow does nothing.

The measurements behind the pictures and their credits are at the foot of the page.

## Logo and typeface

Both are our own. `brand/make_font.py` draws the letters from strokes and writes `site/font/`; `brand/make_logo.py` then writes the logo files in `site/brand/`. The T's bar bends like the horizon from orbit, the e's bar leans by 23.4 degrees, the tilt of the Earth's axis, and in the logo the A is a bare peak.

    pip install shapely fonttools brotli
    python3 brand/make_font.py && python3 brand/make_logo.py

## Sign-ups

The page is static, so a form service has to receive the names. Put its address into `SIGN_UP` at the foot of `site/index.html`; while that is empty, the button and the form stay hidden.

## Licence

Closed: all rights reserved. You may look, and share links. Anything else needs written permission. See [LICENSE](LICENSE).
