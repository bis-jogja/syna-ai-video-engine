import { gsap } from "gsap";

/**
 * Reusable GSAP helpers for SYNA browser-based scenes.
 * Call these from a mounted DOM scene; clean up the returned context
 * when the scene unmounts.
 */
export function createSynaIntro(root) {
  const ctx = gsap.context(() => {
    const title = root.querySelector("[data-syna-title]");
    const subtitle = root.querySelector("[data-syna-subtitle]");

    if (title) {
      gsap.fromTo(
        title,
        { autoAlpha: 0, y: 48, scale: 0.96 },
        { autoAlpha: 1, y: 0, scale: 1, duration: 0.9, ease: "power3.out" }
      );
    }

    if (subtitle) {
      gsap.fromTo(
        subtitle,
        { autoAlpha: 0, y: 20 },
        { autoAlpha: 1, y: 0, duration: 0.7, delay: 0.25, ease: "power2.out" }
      );
    }
  }, root);

  return () => ctx.revert();
}

/** Create a timeline for a scene and return it to the caller. */
export function createSynaTimeline(options = {}) {
  return gsap.timeline(options);
}
