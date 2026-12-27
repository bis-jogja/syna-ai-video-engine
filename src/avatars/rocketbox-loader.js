import * as THREE from "three";
import { FBXLoader } from "three/addons/loaders/FBXLoader.js";

/**
 * Load a locally downloaded Microsoft Rocketbox FBX avatar.
 * Keep Rocketbox assets outside Git and serve them from your asset directory.
 *
 * Example:
 * const avatar = await loadRocketboxAvatar(
 *   "/assets/rocketbox/Professions/Business_Female_01/Export/Business_Female_01_facial.fbx"
 * );
 * scene.add(avatar);
 */
export async function loadRocketboxAvatar(url, { scale = 0.01 } = {}) {
  const loader = new FBXLoader();
  const avatar = await loader.loadAsync(url);
  avatar.scale.setScalar(scale);
  avatar.traverse((object) => {
    if (object.isMesh) {
      object.castShadow = true;
      object.receiveShadow = true;
      if (object.material) {
        const materials = Array.isArray(object.material)
          ? object.material
          : [object.material];
        for (const material of materials) {
          material.needsUpdate = true;
        }
      }
    }
  });
  return avatar;
}

/** Add an AnimationMixer for clips loaded with an avatar or separate FBX file. */
export function createRocketboxAnimator(avatar) {
  const mixer = new THREE.AnimationMixer(avatar);
  return {
    mixer,
    play(clip, { loop = THREE.LoopRepeat, repetitions = Infinity } = {}) {
      const action = mixer.clipAction(clip);
      action.reset();
      action.setLoop(loop, repetitions);
      action.play();
      return action;
    },
    update(deltaSeconds) {
      mixer.update(deltaSeconds);
    },
    stopAll() {
      mixer.stopAllAction();
    },
  };
}
