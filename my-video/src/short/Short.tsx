import React from "react";
import { AbsoluteFill, Html5Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Captions } from "./Captions";
import { useAntonFont } from "./Fonts";
import { Shot } from "./Shot";
import type { ShortProps } from "./types";

/** Dr. Byte vertical Short: shot change about every 2 s, word-by-word captions, whoosh/pop SFX on the cuts. */
export const Short: React.FC<ShortProps> = ({ voice, durationSec, words, shots, sfx, keywords }) => {
  useAntonFont();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const flash = interpolate(frame, [0, 4], [0.85, 0], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {shots.map((s, i) => {
        const from = Math.round(s.start * fps);
        const to = i === shots.length - 1 ? durationInFrames : Math.round(s.end * fps);
        const dur = Math.max(1, to - from);
        return (
          <Sequence key={i} from={from} durationInFrames={dur} premountFor={fps}>
            <Shot shot={s} durationFrames={dur} index={i} />
          </Sequence>
        );
      })}

      <Captions words={words} keywords={keywords} />

      {/* progress line (also the loop cue: it restarts with the video) */}
      <div style={{ position: "absolute", top: 0, left: 0, height: 8, width: `${(frame / durationInFrames) * 100}%`, background: "#FFE600" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash, pointerEvents: "none" }} />

      {voice ? <Html5Audio src={staticFile(voice)} /> : null}
      {sfx.map((e, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(e.at * fps))} durationInFrames={Math.round(fps * 1.2)} layout="none">
          <Html5Audio src={staticFile(e.src)} volume={e.volume ?? 0.6} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export { durationSecToFrames } from "./util";
