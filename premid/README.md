# Discord status with PreMiD

`MissionStrata/` is a PreMiD activity: with the PreMiD browser extension and the Discord app open, Discord shows
"Playing Mission Strata" with what you are doing (main menu, building a car, driving which car on which road at what speed).

The game writes its state into a hidden `<div id="pmd" data-st="{...}">` every 2 seconds (see `presence.ts` for the fields);
the activity reads it. `presence.js` is the same code as `presence.ts` in plain JavaScript, for loading the folder straight into the extension; keep the two in step. `logo.png` (512x512) and `thumbnail.jpg` are served from GitHub Pages for the activity.

## IDs

- Discord application "Mission Strata": `1558359402992636014` (`clientId` in `presence.ts` / `presence.js`). Discord shows its name as "Playing ...".
- Author Discord user ID: `1415798452578811924` (`author.id` in `metadata.json`).

## Running it on your own Discord (developer mode)

1. Install the PreMiD extension and turn on Activity Developer Mode in its settings.
2. Clone https://github.com/PreMiD/Activities, run `npm install` in it, and copy `MissionStrata/` to `websites/M/Mission Strata/`.
3. In the Activities folder run `npx pmd dev "Mission Strata"`. It builds the activity and loads it into the extension;
   it rebuilds on every change.
4. Open the game. Discord shows your status within a few seconds.

## Getting it on PreMiD's public list

Open a pull request to PreMiD/Activities with the folder at `websites/M/Mission Strata/` after `npx pmd build "Mission Strata" --validate`
passes. PreMiD's rules turn down sites served from a single subdomain, so expect it to need its own domain first
(then change `url`, `regExp`, `logo` and `thumbnail` in `metadata.json`).
