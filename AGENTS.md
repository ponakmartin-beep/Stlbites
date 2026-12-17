# Working on STL Bites

STL Bites is a free food discovery app for St. Louis and about 60 miles around it. It is one HTML file plus a few support files, hosted on GitHub Pages.

More than one person or AI assistant works on this repo. Please follow these rules so nobody's changes get lost.

## The one rule

**Edit `src/stl-bites.html`. Never edit `index.html` by hand.**

`index.html` is built from `src/stl-bites.html`. Any change made only to `index.html` is overwritten by the next build.

## Steps for every change

1. Get the latest first: `git pull`
2. Edit `src/stl-bites.html`.
3. Build: `python3 tools/build_site.py src/stl-bites.html .`
   This writes `index.html` and updates the cache version in `sw.js`.
4. Open `index.html` in a browser and check your change works (no console errors, nothing wider than a 320px phone screen).
5. Commit `src/stl-bites.html`, `index.html` and `sw.js` together, with a message that says what changed for users.

## What's in the repo

- `src/stl-bites.html`: the whole app (HTML, CSS, JS and place data). Places are in the `D` array; extra social links are merged in from `SOC_ADD`.
- `tools/build_site.py`: adds the real map (MapLibre + OpenFreeMap), app icons, manifest and offline support to make `index.html`.
- `sw.js`: service worker for offline use. Its `VERSION` is set by the build.
- `manifest.webmanifest`, icons: Home Screen app setup.

## App rules (from the owner)

- Free to use, with no paid services.
- No fast food places.
- Don't copy photos from Instagram, Google or Yelp. Official embeds of a place's own posts, or photos the owner sends in, are fine.
- Contact email: swervogamez@gmail.com.
- When adding a feature, also update the About page, the welcome tour and the "What's new" list (`WNEW` items; bump `WN_KEY` so people see it).
- It must work on phones first, at 320px wide and up, in dark and light themes.
