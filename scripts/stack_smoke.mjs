import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

const checks = [];
async function check(name, fn) {
  try { const value = await fn(); checks.push({ name, ok: true, detail: value ?? "loaded" }); }
  catch (error) { checks.push({ name, ok: false, detail: error.message }); }
}
await check("Three.js", async () => {
  const m = await import("three");
  return m.REVISION ? `revision ${m.REVISION}` : "loaded";
});
await check("GSAP", async () => {
  const m = await import("gsap");
  return m.gsap?.version ?? "loaded";
});
await check("Remotion", async () => {
  const m = await import("remotion");
  return typeof m.AbsoluteFill === "function" ? "core exports available" : "loaded";
});
await check("Remotion Renderer", async () => {
  const m = await import("@remotion/renderer");
  return typeof m.renderMedia === "function" ? "renderMedia available" : "loaded";
});
await check("HyperFrames", async () => {
  const m = await import("hyperframes");
  return Object.keys(m).slice(0, 5).join(", ") || "package loaded";
});
console.log(JSON.stringify(checks, null, 2));
if (checks.some(x => !x.ok)) process.exitCode = 1;
