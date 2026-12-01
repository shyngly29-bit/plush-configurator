# Pip — 3D Plush Configurator (portfolio demo)

Interactive 3D product configurator for a plush mascot. Visitors rotate and zoom the toy, change body and tummy colors, fabric (minky, velvet, knit, corduroy), eye style, hats, scarf, glasses and a chest badge with their own text. They can also download a PNG snapshot or copy a share link that stores the design in the URL.

## Files
| File | What it is |
|---|---|
| `index.html` | The whole web app in one file (Three.js r170 + GSAP from a CDN) |
| `plush.glb` | The model, 1.2 MB, 46 modular meshes, sheen/clearcoat materials |
| `blender/build_plush.py` | Script that builds the model in Blender and exports the GLB |
| `cover/cover.html` | Layout for the 1672×941 portfolio cover |

## Run locally
The GLB has to be served over http, so opening the file directly won't work:
```
python -m http.server 8777
```
Then open http://localhost:8777

## Rebuild the model
```
blender -b -P blender/build_plush.py -- plush.glb
```

## Features
- Modular parts: eyes, hats, scarf and glasses are separate meshes that get toggled with a GSAP scale-in
- Fabric normal maps are generated in the browser on a canvas, so the page downloads no texture files
- Live badge text drawn with a CanvasTexture
- Camera moves to a new angle for each tab, and each change gives the toy a small "squish" animation
- The price updates as options change, and the share link (`#…`) holds the full configuration
- Embed mode: `index.html?embed#<config>` shows only the 3D view, for iframes and covers
- Built mobile-first: a bottom sheet on phones and a side panel on desktop

## Rebuild the cover
```
chrome --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=1672,941 --virtual-time-budget=15000 --screenshot=cover.png http://localhost:8777/cover/cover.html
```
