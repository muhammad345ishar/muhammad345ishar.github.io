# Muhammad Ishar — personal portfolio

A portfolio designed as an engineering datasheet: title strips on every section, specification tables, a portrait drawn like a component package, seven inline SVG figures, a logic-analyzer trace that spells ISHAR, and a contact section laid out as an IC pinout. It has a light “sheet” theme and a dark “board” theme.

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

- `index.html` contains the complete page: introduction, projects, about, coursework, education, leadership, and contact. Every figure is an inline SVG next to the text it illustrates. All content is in the HTML, so it stays available if JavaScript is disabled. The CV and the email, phone, GitHub, and LinkedIn links are ordinary links. A small inline script in the `<head>` picks the theme before the first paint.
- `styles.css` controls the design. The `:root` variables define the “sheet” palette, fonts, page width, and gutters; a second block defines the “board” palette. The contact section and footer always use the board palette. The file is organized by section, and media queries adapt the page to tablets and phones. The reduced-motion query switches off movement while keeping content. A print stylesheet prints the page on white.
- `app.js` adds the theme switch, the mobile navigation, the current-section marker in the navigation, the scroll reveals, the copy-email buttons, and the UART transmitter in the contact section. Text is inserted with `textContent`.
- `assets/` holds two optimized WebP versions of the supplied portrait, the unchanged CV, the favicon, and locally served fonts. The website makes no third-party requests at runtime. Font licenses are included in `assets/fonts/`.
- `server.mjs` uses Node's built-in HTTP server to serve only the website's public files on loopback. `scripts/build.mjs` copies the public website into `dist/`.

## Content and future edits

All education, projects, roles, skills, certifications, and contact details are based on `Muhammad_Ishar_CV_Editorial.pdf`, supplied for this project. Descriptions are lightly edited for the web. The figures are illustrative diagrams, not screenshots or claims about measured results; the token numbers, plots, and evaluation curve in them are examples.

The owner supplied GitHub repository links for Aether Chess, O-Week Token Board, and LTspice Automation. Each has a “View on GitHub” link in its project entry, opening in a new tab. The GitHub and LinkedIn profile links in the contact pinout are the ones used on the owner's other portfolio. Other repository links and live-demo URLs remain omitted until supplied. No testimonials, employment history, performance metrics, client counts, or availability claims have been invented.

To update a project, edit its `<article class="project">` block in `index.html`: the description, the specification rows, and the repository link. To change the design, start with the custom properties at the top of `styles.css`. To replace the portrait or CV, update the files in `assets/` and retain their filenames, or update their links in `index.html`.

Email opens the visitor's email application. The copy buttons provide a second way to contact you. The transmitter builds a `mailto:` link in the browser and opens the visitor's email application with their message. There is no submission backend, and nothing is sent from the page.

## Themes

The switch in the header changes between “sheet” (light) and “board” (dark). A visitor's choice is saved in `localStorage`. Until they choose, the page follows the system's light or dark preference, including without JavaScript. The palettes are the two variable blocks at the top of `styles.css`.

## The UART trace

The trace under the introduction is a real serial frame. Each byte is one start bit (low), eight data bits with the least significant bit first, and one stop bit (high), and the line rests high between bytes. The five bytes are 0x49, 0x53, 0x48, 0x41, and 0x52, the ASCII codes for “ISHAR”. That path is written into `index.html`, so it shows without JavaScript.

The transmitter in the contact section draws the same kind of frame for whatever the visitor types. `frameLevels()` and `tracePath()` in `app.js` turn the UTF-8 bytes into one SVG path, and the row beneath shows each byte in hex. It shows as many of the latest bytes as fit the width. The timing line is the frame length at 9600 baud.

## Checks

The redesign was checked in Chrome at 320, 390, 1033, and 1440 pixels wide, in both themes: layout, horizontal overflow, the theme switch, the mobile navigation, the transmitter, in-page anchors, fonts, and images. `tmp/` is ignored by git; the screenshots and the verification script in it were made for the previous design and no longer match the page.
