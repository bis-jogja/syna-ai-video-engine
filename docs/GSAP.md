# GSAP integration

GSAP (GreenSock Animation Platform) is included for timeline-based animation in SYNA's browser scenes.

## Install

```bash
npm install
```

GSAP is listed in the root `package.json` dependencies.

## Example

Import helpers into a browser scene:

```js
import { createSynaIntro, createSynaTimeline } from "../animation/gsap-presets.js";

const cleanup = createSynaIntro(document.querySelector("#scene"));
const timeline = createSynaTimeline();
timeline.to(".map-marker", { scale: 1.2, duration: 0.3, yoyo: true, repeat: 1 });

// When removing the scene:
cleanup();
timeline.kill();
```

Use GSAP for titles, transitions, map routes, markers, camera-like DOM moves, and synchronized motion graphics. For React/Remotion, create animations within a component lifecycle and clean them up; ensure the animation state is deterministic for frame-based rendering.

## License

GSAP is available under the standard no-charge GSAP license for ordinary use, subject to the current license terms. Check the official terms for special commercial, redistribution, or platform cases:
https://gsap.com/community/standard-license/

## Status

The dependency and helper source are committed. npm installation and an actual rendered animation have not yet been tested in a runtime.
