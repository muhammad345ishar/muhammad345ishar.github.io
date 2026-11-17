# Muhammad Ishar — personal portfolio

A dark, colourful portfolio with a lot of movement: a live circuit board behind the introduction that reacts to the pointer, a skills ticker above a serial signal that spells ISHAR, six project cards that stack while scrolling, each with a picture that floats and glows, and a contact section laid out as an IC pinout.

## Run it

Requires Node.js 20 or newer. There are no npm dependencies to install.

```sh
npm run dev
```

Open http://127.0.0.1:4173. Stop the server with Ctrl+C. Set `PORT` if that port is already in use.

```sh
npm run check   # JavaScript syntax validation
npm run build   # Create the standalone website in dist/
npm run preview # Serve the built dist/ directory locally
```

The site is plain static files at the repository root (`index.html`, `styles.css`, `app.js`, `assets/`), so GitHub Pages can serve the root as it is, with no build step. `npm run build` copies the same files into `dist/` for hosts that want a separate output folder, such as Cloudflare Pages or Netlify. The site uses relative asset paths, so it can live in a subdirectory. No server runtime or API keys are needed on the host. The included Node server is for local preview.

## How the code works

- `index.html` contains the complete page: introduction, projects, about, coursework, education, leadership, and contact. Each project has a picture next to the text it illustrates. All content is in the HTML, so it stays available if JavaScript is disabled. The CV and the email, phone, GitHub, and LinkedIn links are ordinary links.
- `styles.css` controls the design. The `:root` variables define the colours, fonts, page width, and gutters. The file is organized by section, with every animation gathered under “Motion”, and media queries adapt the page to tablets and phones. The reduced-motion query switches off movement while keeping content.
- `app.js` adds the live circuit, the pointer effects, the scroll-driven effects, the mobile navigation, the copy-email buttons, and the UART transmitter in the contact section. Text is inserted with `textContent`.
- `assets/` holds two optimized WebP versions of the supplied portrait, the unchanged CV, the favicon, and locally served fonts. `assets/work/` holds the six project pictures (`01`–`06`) and the about picture (`07-about.webp`) as 1000 px square WebP files, and `08-chip.webp`, the chip package in the contact section. The website makes no third-party requests at runtime. Font licenses are included in `assets/fonts/`.
- `server.mjs` uses Node's built-in HTTP server to serve only the website's public files on loopback. `scripts/build.mjs` copies the public website into `dist/`.

## Content and future edits

All education, projects, roles, skills, certifications, and contact details are based on `Muhammad_Ishar_CV_Editorial.pdf`, supplied for this project. Descriptions are lightly edited for the web. The pictures on the project cards and in the about section are illustrations, not screenshots of the projects.

The owner supplied GitHub repository links for Aether Chess, O-Week Token Board, and LTspice Automation. Each has a “View on GitHub” link in its project entry, opening in a new tab. The GitHub and LinkedIn profile links in the contact pinout are the ones used on the owner's other portfolio. Other repository links and live-demo URLs remain omitted until supplied. No testimonials, employment history, performance metrics, client counts, or availability claims have been invented.

To update a project, edit its `<article class="card">` block in `index.html`: the description, the bullet points, the tags, and the repository link. Each card's colour is the `--c` value on that element. To change the design, start with the custom properties at the top of `styles.css`. To replace the portrait or CV, update the files in `assets/` and retain their filenames, or update their links in `index.html`. To replace a project picture, save a square WebP over the matching file in `assets/work/`; keep the subject in the middle on a very dark background, because the sides of the picture fade into the card's dark screen. The chip package is drawn as a border image in three bands (see `.chip-body` in `styles.css`); a replacement needs the same 360 x 578 size, a transparent background, and the notch and pin-1 dimple in the same places.

Email opens the visitor's email application. The copy buttons provide a second way to contact you. The transmitter builds a `mailto:` link in the browser and opens the visitor's email application with their message. There is no submission backend, and nothing is sent from the page.

## Motion

Movement comes in four kinds. All of it stops for visitors whose system asks for reduced motion.

- **The live circuit.** `createCircuit()` in `app.js` grows traces on a grid with random walkers that never cross, then runs pulses along them on a canvas. The board lights up under the pointer, and moving or clicking sends extra pulses. It pauses while the introduction is off screen or the tab is hidden, and it caps the canvas at 1.5 device pixels per CSS pixel.
- **Scroll.** One throttled handler drives the progress bar, the stacking project cards, the statement that lights up word by word, and the timeline that fills. Each card shrinks and dims by how many later cards cover it. Cards only stack when every card fits on screen; otherwise, and on small screens, they scroll normally.
- **Pointer.** On mouse devices a ring and a soft light follow the pointer, buttons marked `.magnetic` lean toward it, the portrait and role cards tilt, the toolbox pills step aside, and clicks throw small sparks. The spinning sticker and the star in the contact section are spark buttons on every device.
- **Pictures.** Each picture floats slowly, a light in the card's colour breathes over it, and a little dust drifts past. This is CSS only and rests while the picture is off screen. With a mouse, the picture leans away from the pointer and the light follows it (`app.js` sets `--mx` and `--my`).

## The UART trace

The band under the ticker is a real serial frame scrolling past. Each byte is one start bit (low), eight data bits with the least significant bit first, and one stop bit (high), and the line rests high between bytes. The five bytes are 0x49, 0x53, 0x48, 0x41, and 0x52, the ASCII codes for “ISHAR”. That path is written into `index.html`, so it shows without JavaScript.

The transmitter in the contact section draws the same kind of frame for whatever the visitor types. `frameLevels()` and `tracePath()` in `app.js` turn the UTF-8 bytes into one SVG path, and the row beneath shows each byte in hex. It shows as many of the latest bytes as fit the width. The timing line is the frame length at 9600 baud.

## Checks

The redesign was checked in Chrome at 320, 390, 1024, and 1440 pixels wide: layout, horizontal overflow, the stacking cards, the mobile navigation, the transmitter, the spark buttons, in-page anchors, and images, with motion on and with reduced motion. It was not checked in Safari or Firefox. `tmp/` is ignored by git; `tmp/qa-harness.html` shows the page in several scrolled frames at once, and the older screenshots there were made for a previous design.
