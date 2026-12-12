# Muhammad Ishar — Portfolio

An illustrated, single-page portfolio for an electrical engineering student at PIEAS. The site pairs two ink portraits of Islamabad with project notes, a five-switch stepper motor model, three interactive examples and a small serial transmitter.

## Run locally

Node.js 20 or newer is sufficient. There are no packages to install.

```sh
npm run dev
npm run check
npm run build
npm run preview
```

The development and preview servers use http://127.0.0.1:4173 by default. Run one at a time or set `PORT` to change the port. GitHub Pages can serve the repository root directly. The build command copies public files into `dist/` for a standalone static host.

## Update the site

- Edit the introduction, work, education and links in `index.html`. Each featured article has a matching demo template, for example `#aether` and `#aether-demo`.
- Adjust the two colour palettes and breakpoints in `styles.css`. The default is warm paper. Night mode switches to a separate illustration and stores the selection in the visitor’s browser.
- The illustrations in `assets/ink/` are AI-generated editorial artwork. The two versions of the cover use the original portfolio portrait as their reference. Project illustrations are conceptual. The original CV remains in `assets/Muhammad-Ishar-CV.pdf`. The new web fonts live in `assets/fonts/`.
- `app.js` handles navigation, project sheets, theme, demos and contact. The only stored preference is the colour theme. With scripts off, project notes, contact links, CV, and coursework remain in the page.
- The separate `sketchbook/` site is independent of this homepage.

## Portfolio lettering

Ishar Qalam is the display face for the name, headings and project titles. Its roman alphabet, numerals, punctuation, fi and fl ligatures, and signature are drawn from pen contours in `scripts/qalam.py`. The web font is `assets/fonts/ishar-qalam.woff2`.

To set the signature, type `Ishar` with the original casing in Ishar Qalam and enable discretionary ligatures (OpenType `dlig`). In the browser this is `font-variant-ligatures: discretionary-ligatures`. Elsewhere the same five letters render normally. Version 3 adds a stylistic set (`ss01`) with hand-drawn M, S, A, J and L capitals and a joined pair of m letters. The name and chapter headings use these alternates. The lettering remains searchable and selectable.

## Five strokes

The design takes its horizontal lines and tapered curves from Ishar’s marker lettering. The portrait has five links in drawing order, leading to Work, Bench, About, Journey and Contact. Each link highlights on hover or keyboard focus. The navigation stays available separately, including on phones. As the page scrolls, the header emblem marks the current section in red. Each chapter adds another downstroke. The horizontal strokes become the waveform that opens the signal lab.

The artwork is inline SVG. The curve joining the name to the portrait follows the actual bounds of the text after the font loads and on resize. On narrow screens the portrait carries its own set of lines. With reduced motion enabled the drawing appears immediately. The emblem is a separate drawing for the website.

Ishar Cut Regular, Medium and Bold remain the companion sans for the small interface and body copy. Both typefaces work offline. Rebuilding them is optional. Run from the project root with Python and the following dependencies.

```sh
python3 -m pip install "fonttools[woff]" skia-pathops
python3 scripts/qalam.py
python3 scripts/typeface.py
```

The sources build the WOFF2 files in `assets/fonts/` and TrueType copies in `tmp/` without importing other fonts.

## Interactive examples

**Aether Chess** presents three tactics from the engine’s [regression positions](https://github.com/muhammad345ishar/aether-chess/blob/f977077259e1ec7d9b8fdfc995fbba42fd8de9bb/tests/positions.json). All legal white choices for each exercise are included. Black’s responses are calculated in advance by the C++ engine at depth 6. The last exercise applies the engine’s fifty-move draw rule. Opening perft counts at depths 1 through 6 are tabulated separately.

To refresh the replies, put a checkout of [Aether Chess](https://github.com/muhammad345ishar/aether-chess) next to this project and run these optional commands from the site root.

```sh
src=../aether-chess/src
mkdir -p tmp
c++ -std=c++17 -O2 -I"$src" scripts/studies.cpp "$src/evaluation.cpp" "$src/notation.cpp" "$src/position.cpp" "$src/search.cpp" -o tmp/studies
tmp/studies > tmp/positions.js && mv tmp/positions.js assets/aether.js
```

**On my bench** models a four-phase stepper in the browser. The first two switches select one coil (00), two coils (01), half steps (10) or off (11). The remaining three select a zero-based sequence index. Full-step patterns repeat after four rows. The rotor points along the resultant field in a simplified four-pole drawing. Run advances the virtual inputs every 700 ms and stops when the bench leaves the screen. The sequencer illustrates the truth table without simulating motor dynamics.

**Signal lab** plots ideal first-order RC low-pass and high-pass circuits in periodic steady state. The input amplitude is 1 V peak. The sine response uses the complex gain of the filter. Each half-cycle of the square response follows exponential charging or discharging, with capacitor peak magnitude `tanh(1/(4fRC))`. The output across the resistor is the input minus the capacitor voltage. The display spans three cycles. Each slider reports the physical unit corresponding to the logarithmic scale. The lab runs in the browser independently of LTspice.

**O-Week** demonstrates a single desk in memory. Up to five tokens can wait at once. Closing and reopening the sheet resets the example. This demo is separate from the university registration system.

**Send a signal** shows the last five UTF-8 bytes as a UART waveform with one low start bit, eight data bits in least-significant-bit order and one high stop bit per byte. Duration is calculated for the whole message at 9600 baud. Transmit opens an email draft via `mailto:`. No site backend receives the message.
