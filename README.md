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
- The brush strokes beside the moon toggle Vermilion and Lapis. Each has a day and a night setting. A first visit uses warm paper and Vermilion. Append `?palette=lapis` or `?palette=vermilion` to preview a specific palette. The Lapis illustration filters in `app.js` map the same artwork to gold and blue washes. Palette colours and breakpoints live in `styles.css`.
- The illustrations in `assets/ink/` are AI-generated editorial artwork. The two versions of the cover use the original portfolio portrait as their reference. Project illustrations are conceptual. The original CV remains in `assets/Muhammad-Ishar-CV.pdf`. The new web fonts live in `assets/fonts/`.
- `app.js` handles navigation, project sheets, theme, demos and contact. The browser remembers the ink palette and day or night setting separately. With scripts off, project notes, contact links, CV, and coursework remain in the page.
- The separate `sketchbook/` site is independent of this homepage.

## Portfolio lettering

Ishar Ink Studio is the redesigned Latin variable font for this portfolio. Text sizes keep the connections broad and the letters open. At display sizes the strokes gain contrast, and the curved exits echo the marker strokes in the illustrations. Both `index.html` and `assets/fonts.css` point to the same local web font, `assets/fonts/ishar-ink-studio.woff2`.

The weight axis (`wght`, 400–700) controls pressure. Optical size (`opsz`, 14–84) controls the contrast and spacing. The About section includes a live specimen. Standard ligatures join fi and fl. The clock and lab readings use tabular digits (`tnum`).

To set the red wordmark, type `Ishar` with that capitalization and enable discretionary ligatures (`dlig`). The original Latin wordmark drawing comes from `scripts/qalam.py`. The name stays searchable and selectable.

## Five strokes

The design takes its horizontal lines and tapered curves from Ishar’s marker lettering. The portrait has five links in drawing order, leading to Work, Bench, About, Journey and Contact. Each link highlights on hover or keyboard focus. The navigation stays available separately, including on phones. As the page scrolls, the header emblem marks the current section in red. Each chapter adds another downstroke. The horizontal strokes become the waveform that opens the signal lab.

The signature uses the live text in the heading. An SVG mask follows the pen strokes in `scripts/qalam.py` for the first second, then lifts away. The curve joining the name to the portrait follows the text after the font loads and on resize. On narrow screens the portrait carries its own lines. With reduced motion enabled the drawing appears immediately. Hovering or focusing a navigation link highlights the corresponding stroke on the portrait.

### Updating the typeface

The Studio web font is checked in. For a new Studio export, update the WOFF2 file and keep the preload in sync with the font URL in the stylesheet.

The original Ishar Ink generator predates the Studio letterforms. To rebuild that earlier family, run these commands from the project root.

```sh
python3 -m pip install "fonttools[woff]" skia-pathops
python3 scripts/ink.py
```

The build writes the web font to `assets/fonts/ishar-ink.woff2` and the variable and static TrueType files to `tmp/ink/`.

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

**Signal lab** plots ideal first-order RC low-pass and high-pass circuits in periodic steady state. Sine and Square show three cycles at 1 V peak. The sine response uses the complex gain of the filter. Each half-cycle of the square response follows exponential charging or discharging, with capacitor peak magnitude `tanh(1/(4fRC))`. The output across the resistor is the input minus the capacitor voltage. The lab runs in the browser independently of LTspice.

**Draw** lets visitors sketch one cycle with a mouse, finger or pen. With the graph focused, Left and Right move between points, Shift moves ten points at a time, and Up and Down change the voltage by 0.05 V. Undo steps back through the last 32 edits. Closing the lab puts the drawing on the five lines beside Signal lab on the cover. Reset restores the original trace. The sketch stays in memory until reset or reload.

The drawing has 120 equally spaced samples limited to ±1 V. The circuit model solves each linear segment and sets the starting capacitor voltage equal to the ending voltage. Peak-to-peak measurements include turning points between samples.

**O-Week** demonstrates a single desk in memory. Up to five tokens can wait at once. Closing and reopening the sheet resets the example. This demo is separate from the university registration system.

**Send a signal** shows the last five UTF-8 bytes as a UART waveform with one low start bit, eight data bits in least-significant-bit order and one high stop bit per byte. Duration is calculated for the whole message at 9600 baud. Transmit opens an email draft via `mailto:`. No site backend receives the message.
