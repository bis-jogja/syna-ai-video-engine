import React from "react";
import { Composition, registerRoot } from "remotion";

const SynaHelloWorld = () => {
  return (
    <div
      style={{
        flex: 1,
        backgroundColor: "#101827",
        color: "#ffffff",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexDirection: "column",
        fontFamily: "Arial, sans-serif",
      }}
    >
      <div style={{ fontSize: 76, fontWeight: 800, letterSpacing: 8 }}>SYNA</div>
      <div style={{ marginTop: 18, fontSize: 28, color: "#93c5fd" }}>
        AI VIDEO ENGINE
      </div>
    </div>
  );
};

const RemotionRoot = () => (
  <Composition
    id="SynaHelloWorld"
    component={SynaHelloWorld}
    durationInFrames={150}
    fps={30}
    width={1920}
    height={1080}
  />
);

registerRoot(RemotionRoot);
