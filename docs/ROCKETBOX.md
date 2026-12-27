# Microsoft Rocketbox for SYNA AI Studio

Microsoft Rocketbox is a library of 115 rigged human avatars. It is an asset library, not a server-side service or npm package.

- Official repository: https://github.com/microsoft/Microsoft-Rocketbox
- License: MIT (retain the copyright and license notices).
- Source assets: FBX models and textures; large download, roughly 10 GB for the full collection.
- Three.js integration: use `src/avatars/rocketbox-loader.js` with the FBXLoader addon.

## Setup

1. Open the official repository and download the library, or use Git LFS/archive download options provided upstream.
2. Extract only the selected character folders and required textures.
3. Put them under `public/assets/rocketbox/` in the deployed web application, preserving relative paths.
4. Load a selected FBX with `loadRocketboxAvatar()`.
5. Load compatible motion clips and play them with the returned animation mixer.

Do not add the full library to this Git repository: it is large and would make normal clones and deployment unnecessarily heavy. The repo contains only the loader/integration code.

## Current installation status

- Three.js FBX loader helper: committed.
- Setup and license notes: committed.
- 115 model assets: not downloaded into this repository.
- Live browser test / avatar animation: not yet run.
- Automated character-to-voice lip sync: not configured. The upstream HeadBox work is a separate facial-animation extension and needs its own compatibility work.

## Useful upstream projects

- MoveBox for Microsoft Rocketbox: https://github.com/microsoft/MoveBox-for-Microsoft-Rocketbox
- HeadBox: https://github.com/openVRlab/Headbox

These are separate projects, not dependencies automatically installed by this integration.
