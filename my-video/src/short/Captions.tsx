import React, { useMemo } from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT } from "./Fonts";
import type { Word } from "./types";

type Chunk = { words: Word[]; start: number; end: number };

const clean = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");

/** Group words into short on-screen chunks: max 3 words / 16 letters, break after punctuation. */
export const makeChunks = (words: Word[]): Chunk[] => {
  const chunks: Chunk[] = [];
  let cur: Word[] = [];
  const flush = () => {
    if (cur.length) {
      chunks.push({ words: cur, start: cur[0].start, end: cur[cur.length - 1].end });
      cur = [];
    }
  };
  for (const w of words) {
    const letters = cur.reduce((n, x) => n + x.word.length, 0) + w.word.length;
    if (cur.length >= 3 || letters > 16) flush();
    cur.push(w);
    if (/[.!?:,;]$/.test(w.word)) flush();
  }
  flush();
  // each chunk stays until the next one starts (no flicker), max 0.35 s after its last word
  return chunks.map((c, i) => ({
    ...c,
    end: Math.min(chunks[i + 1] ? chunks[i + 1].start : c.end + 0.35, c.end + 0.35),
  }));
};

export const Captions: React.FC<{ words: Word[]; keywords: string[] }> = ({ words, keywords }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const chunks = useMemo(() => makeChunks(words), [words]);
  const chunk = chunks.find((c) => t >= c.start - 0.02 && t < c.end);
  if (!chunk) return null;

  const chunkFrame = Math.max(0, frame - Math.round(chunk.start * fps));
  const pop = spring({ frame: chunkFrame, fps, config: { damping: 11, stiffness: 220, mass: 0.6 } });
  const chunkScale = interpolate(pop, [0, 1], [0.55, 1]);

  return (
    <div
      style={{
        position: "absolute",
        left: 60, // keeps clear of the right 15 % (like / comment buttons)
        width: 1080 * 0.78,
        top: 1920 * 0.56, // above the bottom 20 % (title bar), below the face area
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: "4px 48px",
        transform: `scale(${chunkScale})`,
        transformOrigin: "50% 50%",
        opacity: interpolate(chunkFrame, [0, 2], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {chunk.words.map((w, i) => {
        const active = t >= w.start - 0.01 && t < w.end + 0.04;
        const passed = t >= w.end + 0.04;
        const key = keywords.includes(clean(w.word));
        const wf = Math.max(0, frame - Math.round(w.start * fps));
        const wpop = active
          ? interpolate(spring({ frame: wf, fps, config: { damping: 8, stiffness: 300, mass: 0.5 } }), [0, 1], [0.9, key ? 1.08 : 1.04])
          : 1;
        return (
          <span
            key={i}
            style={{
              fontFamily: FONT,
              fontSize: 108,
              lineHeight: 1.05,
              letterSpacing: 2,
              textTransform: "uppercase",
              color: active ? "#FFE600" : "#FFFFFF",
              opacity: passed || active ? 1 : 0.92,
              WebkitTextStroke: "12px #000",
              paintOrder: "stroke fill",
              textShadow: "0 8px 0 rgba(0,0,0,0.65), 0 0 30px rgba(0,0,0,0.5)",
              transform: `scale(${wpop})`,
              display: "inline-block",
            }}
          >
            {w.word.replace(/[.,;:]+$/, "")}
          </span>
        );
      })}
    </div>
  );
};
