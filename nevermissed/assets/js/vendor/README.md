# Vendored scripts

## vapi-web-3.1.1.js

Vapi's browser SDK ([@vapi-ai/web](https://github.com/VapiAI/client-sdk-web) 3.1.1, MIT),
bundled into one ES module so the static site needs no build step or CDN.
`assets/js/main.js` imports it only when a visitor clicks a "talk to Ava" button.

To update to a newer SDK version (Node 22+):

```bash
mkdir vapi-build && cd vapi-build && npm init -y
npm install @vapi-ai/web@<version> esbuild
printf "import V from '@vapi-ai/web';\nexport default (V && V.default) || V;\n" > entry.mjs
npx esbuild entry.mjs --bundle --format=esm --minify --target=es2019 --platform=browser --legal-comments=eof --outfile=vapi-web-<version>.js
```

Copy the output here and update `sdk` in `build.mjs` (search for `vapi-web-`), then rebuild the site.
