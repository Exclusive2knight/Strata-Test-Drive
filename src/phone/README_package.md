# Mission Strata Phone Apps

48 self-contained HTML apps: 24 apps in separate iOS and Android styles. Car owner apps are excluded.

**Start with `Mission_Strata_Phone_Preview.html`.** Open it in a modern browser, choose a phone and app, and use the Unfold checkbox for a wider layout. This preview embeds every screen and asset and needs no server. Download/open the file in a browser if your file viewer disables JavaScript.

Use the individual files from `iOS/` or `Android/` inside the game phone. Each includes its own HTML, CSS, JavaScript, SVG icons and any images/font data it uses. There are no outside runtime libraries, font servers, API keys or CDN dependencies. The game supplies its own status bar and home indicator; neither is drawn by an app.

## Included apps

| App | iOS file | Android file |
|---|---|---|
| Browser | Safari.html | Chrome.html |
| Northline | Northline.html | Northline.html |
| Wallet | Wallet.html | Wallet.html |
| Maps | Maps.html | Maps.html |
| Google Maps | GoogleMaps.html | GoogleMaps.html |
| Waze | Waze.html | Waze.html |
| Music | Music.html | Music.html |
| Phone | Phone.html | Phone.html |
| Messages | Messages.html | Messages.html |
| Mail | Mail.html | Mail.html |
| Weather | Weather.html | Weather.html |
| Clock | Clock.html | Clock.html |
| Calendar | Calendar.html | Calendar.html |
| Photos | Photos.html | Photos.html |
| Settings | Settings.html | Settings.html |
| Google | Google.html | Google.html |
| Store | AppStore.html | PlayStore.html |
| Stocks | Stocks.html | Stocks.html |
| Garage | Garage.html | Garage.html |
| Gig Jobs | GigJobs.html | GigJobs.html |
| Auction | Auction.html | Auction.html |
| Lottery | Lottery.html | Lottery.html |
| Uber | Uber.html | Uber.html |
| Rent-A-Car | Rent-A-Car.html | Rent-A-Car.html |

## Behavior

- Northline, Wallet, Garage, jobs, auctions, lottery, rides and rentals share game money and demo state. Purchases and auction wins update Garage; job completion adds earnings. Bids hold funds until settlement.
- Messages, mail, contacts, calls, calendar events, favorites, settings, app installs and browser history are interactive and saved locally in standalone mode.
- Maps support pan/zoom, destination search, route preview and navigation actions. Waze also sends road reports.
- Music has original synthesized preview audio, playback controls, track seeking, volume and favorites. The Android presentation follows YouTube Music styling.
- Clock supports alarm editing, a wall-clock timer and stopwatch/laps. Alarms ring while Clock is mounted. Let the game schedule background alarms when the iframe is closed.
- Press feedback, sheet transitions, screen fades, message entrance and number selection animations are included, with reduced-motion support.
- Folded phone layouts start around 360 CSS pixels; wider panes and grids activate at 650 pixels. Messages, Mail and Settings gain side-by-side panes. Other apps gain wider cards, maps or controls.

These are authored game recreations based on public references. Visual matching is approximate. All balances, quotes, weather, transactions, contacts and route data are fictional game data. The map is an illustrative Mission Strata map. Browser/search screens browse a built-in game catalog; external URLs are exposed through a game hook. Calls, mail, bank transfers, rides, rentals and store installs operate inside the simulation. Music uses original preview tones rather than a streaming catalog.

Factory vehicle photos in Garage, Auction, Rentals and Photos are reference assets from the existing AutoBrowser package. Replace them with your own game captures through the asset API. No owner app or owner app PNG icon set is included.

## Game connection

Read `INTEGRATION.md` and `ACTIONS.md`. All game-changing controls call the clearly marked `onAction(action, payload)` function in `source/runtime.js`, which is also embedded in every HTML file.

The included `integration/phone-bridge.js` connects a parent game to an app iframe with an origin-checked request/acknowledgment protocol. The game approves an action and supplies the resulting state. Rejections and timeouts keep the app from applying a local success. The adapter is supplied but has not been connected to your Mission Strata game repository.

`manifest.json` lists all files and the seven requested phones/prices. The viewport sizes in that manifest are logical design test sizes, not measured hardware dimensions.

## Developer preview and rebuilding

The separate `index.html` preview includes a test game bridge and a “Reject next game action” control. Serve this folder over localhost or HTTPS for that preview and the browser test pages. For example:

```sh
python3 -m http.server 8080
```

Then visit `http://localhost:8080/index.html`. `qa.html` runs the 264 layout cases. `functional-qa.html` runs 46 UI workflows with an isolated demo save.

The editable code is in `source/`. Rebuild with Python 3 (standard library only):

```sh
python3 source/build.py
```

This writes a fresh `dist/` folder containing the 48 app files, manifest, integration adapter, portable preview and developer preview/test pages.

Run the logic, adapter and static checks with Node.js 20+ and Python 3:

```sh
node --test tests/core.test.js tests/bridge.test.mjs
python3 tests/static.test.py
```

The static test expects rebuilt files in `dist/`, so run the build first. See `VALIDATION.md` for observed results and limits.
