# Muhammad Ishar — Portfolio

An illustrated, single-page portfolio for an electrical engineering student at PIEAS. The site pairs two ink portraits of Islamabad with project notes, three interactive examples and a small serial transmitter.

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

## Ishar Cut

The portfolio uses four original, locally served WOFF2 fonts. Regular and Medium cover paragraphs, navigation and labels. Bold and Black are for headings and display lettering. The name alone leans seven degrees to match the MI mark. Digits have a constant advance within each weight. The character set includes printable ASCII, typographic punctuation, arrows, and symbols for electrical units.

`scripts/typeface.py` contains the original outlines, widths and kerning. It takes no font files as input. Rebuilding the typeface is optional. The website runs from the supplied web fonts.

```sh
python3 -m pip install "fonttools[woff]" skia-pathops
python3 scripts/typeface.py
```

The script writes the four web fonts to `assets/fonts/` and installable TrueType copies to `tmp/`.

## Interactive examples

**Aether Chess** uses tabulated starting-position perft counts at depths 1 to 6. It counts legal move sequences, including transpositions. The C++ search engine runs separately.

**Signal lab** plots an ideal first-order RC low-pass circuit in periodic steady state. The input amplitude is 1 V peak. The sine response uses the complex gain of the filter. Each half-cycle of the square response follows exponential charging or discharging, with peak magnitude `tanh(1/(4fRC))`. The display spans three cycles. Each slider reports the physical unit corresponding to the logarithmic scale. The lab runs in the browser independently of LTspice.

**O-Week** demonstrates a single desk in memory. Up to five tokens can wait at once. Closing and reopening the sheet resets the example. This demo is separate from the university registration system.

**Send a signal** shows the last five UTF-8 bytes as a UART waveform with one low start bit, eight data bits in least-significant-bit order and one high stop bit per byte. Duration is calculated for the whole message at 9600 baud. Transmit opens an email draft via `mailto:`. No site backend receives the message.
