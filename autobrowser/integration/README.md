# Add AutoBrowser to Mission Strata

This adapter is for the HTML/WebGL game. It opens the car websites as a full-screen mobile-friendly dealership, pauses your controls through a callback, and receives the selected build. It does not include a 3D engine or vehicle models.

1. Copy all files from the source ZIP's `dist/` folder into your game's `autobrowser/` folder. Keep the file/folder structure.
2. Import the adapter in your game's JavaScript module and connect its callback to your existing vehicle factory:

```js
import { createDealership, mapBuild } from './autobrowser/integration/strata-dealership.mjs';

const mapping = await fetch('./autobrowser/integration/game-vehicle-map.json').then(r => r.json());

const dealership = createDealership({
  // Implement these two callbacks using the functions in YOUR game:
  setPaused(paused) { /* pause/resume driving input and physics here */ },
  async onBuild(build) {
    const vehicle = mapBuild(build, mapping);
    // Spawn vehicle.vehicle using your existing vehicle factory.
    // Apply vehicle.options.trim/paint/wheel/interior to actual game assets.
    // Only return after the car was loaded successfully; throw on failure.
  }
});

// Call this from your phone's Browser/Dealership app or a garage button.
document.querySelector('#open-dealership').onclick = () => dealership.open();
```

3. Fill `game-vehicle-map.json` with your actual vehicle, material, wheel-mesh and cabin IDs. Entries default to null because asset names from your latest game have not been supplied. Unknown or unmapped selections produce a message instead of guessing a car/finish.

Example mapping SHAPE (the asset names are illustrative; replace them):

```json
{
  "lincoln/nautilus-2026": {
    "vehicle": "YOUR_GAME_NAUTILUS_ASSET_ID",
    "trim": { "premiere": "YOUR_PREMIERE_TRIM_ID" },
    "paint": { "premiere-infinite-black": "YOUR_BLACK_PAINT_MATERIAL_ID" },
    "wheel": { "premiere-wheel-id": "YOUR_WHEEL_MESH_ID" },
    "interior": { "premiere-cabin-id": "YOUR_CABIN_ID" }
  }
}
```

The generated mapping file contains the real manufacturer option IDs from the catalog. Use those keys rather than the illustrative keys above. Rivian sends its factory codes and normalized selected IDs too.

## What the adapter receives

`onBuild(build)` receives `{brand, model, modelName, year, options:{trim,paint,wheel,interior}, factoryCodes, requests, referenceEstimate}`. This only describes a design. It does not create the 3D meshes or automatically change materials, tires, handling, sounds, or physics. Add model-specific logic where your game already loads vehicles. New paint should change body materials only; wheel changes should replace the wheel meshes; interior changes should select the actual matching cabin materials/meshes. Do not tint the whole vehicle image or mesh.

Use your own game currency/catalog prices for purchases. Never trust the browser's manufacturer MSRP as a server-authoritative game price. For multiplayer, validate the chosen IDs, ownership and currency on your game server.

## Run and verify

Use the same web origin for the game and its `autobrowser/` subfolder. Serve with HTTP/HTTPS, not file://. The bridge checks the exact message origin and iframe window. It uses postMessage with an explicit target origin, following MDN: https://developer.mozilla.org/en-US/docs/Web/API/Window/postMessage

Open `integration-demo.html` to see the connection working without a game engine. A successful callback closes the overlay and restores game controls. A failed callback keeps the browser open and displays its error. “Back to game” also closes the overlay. The parent game must provide the actual spawn/apply code.
