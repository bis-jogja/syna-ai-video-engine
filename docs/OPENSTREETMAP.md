# OpenStreetMap integration

SYNA uses Leaflet to display OpenStreetMap tiles and add markers/routes.

## Install

```bash
npm install
```

Leaflet is declared in the root `package.json`.

## Example

```js
import { createOSMMap, addOSMMarker, addOSMRoute } from "./src/maps/osm.js";

const map = createOSMMap(document.getElementById("map"), {
  center: [-7.5666, 110.8167],
  zoom: 12,
});

addOSMMarker(map, [-7.5666, 110.8167]);
addOSMRoute(map, [
  [-7.5666, 110.8167],
  [-7.575, 110.825],
]);
```

The map container must have a defined height, for example `height: 480px`.

## Tile policy and attribution

The default tile URL is the OpenStreetMap Foundation standard raster tile endpoint. Use it only for normal interactive map viewing. Do not bulk-download, prefetch, scrape, or use it as a headless tile source for automated video rendering. Keep the visible attribution `© OpenStreetMap contributors`.

For repeated or automated video renders, use a tile provider whose terms explicitly permit that workload, or host your own OSM-derived tiles. Open map data is free under ODbL; public tile servers are not an unlimited free rendering API.

References:
- https://operations.osmfoundation.org/policies/tiles/
- https://www.openstreetmap.org/copyright
