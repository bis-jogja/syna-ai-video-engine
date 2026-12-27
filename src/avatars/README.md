# Rocketbox avatar integration

This folder contains a lightweight Three.js FBX loader and animation-mixer helper. It does not contain Microsoft's character files.

## Get the assets

Download the official Microsoft Rocketbox library from:

https://github.com/microsoft/Microsoft-Rocketbox

Keep the license/copyright notices and the original asset folder structure. The library is large (roughly 10 GB in source form), so download only the characters and animation files needed for a project.

Place downloaded files outside version control, for example:

```text
public/
  assets/
    rocketbox/
      Professions/
        Business_Female_01/
          Export/
          Textures/
```

The exact folder names depend on the avatar selected from the upstream library.

## Load an avatar

```js
import { loadRocketboxAvatar, createRocketboxAnimator } from "./rocketbox-loader.js";

const avatar = await loadRocketboxAvatar(
  "/assets/rocketbox/Professions/Business_Female_01/Export/Business_Female_01_facial.fbx"
);
scene.add(avatar);

const animator = createRocketboxAnimator(avatar);
```

Call `animator.update(deltaSeconds)` from the Three.js render loop. To animate the avatar, load a compatible FBX animation clip and pass it to `animator.play(clip)`. Skeleton hierarchies and naming must be compatible; retargeting may be required for clips from other rigs.

## Notes

- The default scale factor is 0.01, which is common for centimeter-based FBX assets; inspect the model and adjust as needed.
- FBX texture paths may need correction after extraction. Serve the original texture files alongside the avatar.
- For browser delivery, consider converting selected FBX assets to glTF/GLB after validating materials, skeletons, and animations.
- Do not commit the full asset library or large binary files to the engine repository.
- Microsoft Rocketbox is MIT-licensed. Preserve the upstream copyright and license notices.

## Status

Loader source committed. Avatar files have not been downloaded, loaded, or rendered in a running Three.js scene yet.
