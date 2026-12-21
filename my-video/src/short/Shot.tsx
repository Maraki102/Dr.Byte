import React from "react";
import { Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT } from "./Fonts";
import type { ShotSpec } from "./types";

/** One shot: footage with a slow zoom/pan, a punch-in on the cut, optional shake, optional label card. */
export const Shot: React.FC<{ shot: ShotSpec; durationFrames: number; index: number }> = ({ shot, durationFrames, index }) => {
  const frame = useCurrentFrame(); // local to the Sequence
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [0, durationFrames], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) });

  const base = shot.motion === "out" ? interpolate(p, [0, 1], [1.2, 1.04]) : interpolate(p, [0, 1], [1.04, 1.2]);
  const punch = interpolate(frame, [0, 7], [0.1, 0], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const scale = base + punch;

  let tx = 0;
  let ty = 0;
  const travel = 46;
  if (shot.motion === "left") tx = interpolate(p, [0, 1], [travel, -travel]);
  if (shot.motion === "right") tx = interpolate(p, [0, 1], [-travel, travel]);
  if (shot.motion === "up") ty = interpolate(p, [0, 1], [travel, -travel]);

  if (shot.shake) {
    const amp = interpolate(frame, [0, fps * 1.2], [16, 4], { extrapolateRight: "clamp" });
    tx += Math.sin(frame * 2.7) * amp + Math.sin(frame * 5.1) * amp * 0.4;
    ty += Math.cos(frame * 3.3) * amp * 0.8;
  }

  const labelIn = interpolate(frame, [3, 10], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: "#0b0b10" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
          filter: "contrast(1.12) saturate(1.12) brightness(0.92)",
        }}
      >
        {shot.src ? (
          shot.src.endsWith(".mp4") || shot.src.endsWith(".webm") ? (
            <OffthreadVideo src={staticFile(shot.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          ) : (
            <Img src={staticFile(shot.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          )
        ) : (
          <div
            style={{
              width: "100%",
              height: "100%",
              display: "flex",
              alignItems: "flex-start", // text sits in the top half, captions own the middle
              justifyContent: "center",
              paddingTop: 430,
              background: `radial-gradient(circle at ${index % 2 ? 30 : 70}% 40%, #1d2b6b 0%, #0b0b10 70%)`,
            }}
          >
            <span style={{ fontFamily: FONT, fontSize: 150, color: "#FFE600", textAlign: "center", padding: 80, lineHeight: 1.05, whiteSpace: "pre-line" }}>
              {shot.cardText}
            </span>
          </div>
        )}
      </div>
      {/* dramatic vignette: dark edges keep the subject and the captions readable */}
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 40%, rgba(0,0,0,0.62) 100%)" }} />
      {shot.label ? (
        <div
          style={{
            position: "absolute",
            top: 190,
            left: 70,
            transform: `scale(${labelIn}) rotate(-3deg)`,
            transformOrigin: "0% 50%",
            background: "#FFE600",
            color: "#000",
            fontFamily: FONT,
            fontSize: 88,
            padding: "6px 30px",
            letterSpacing: 2,
            boxShadow: "10px 10px 0 #000",
          }}
        >
          {shot.label}
        </div>
      ) : null}
    </div>
  );
};
