import React from "react";
import { loadFont } from "@remotion/google-fonts/Anton";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Reusable 1080x1920 / 30 fps Short. Everything comes from props (see shorts-props.example.json).
export type Word = { word: string; start: number; end: number };
export type Scene = { src: string; start: number; end: number };
export type ShortProps = {
  voice: string; // file in public/
  words: Word[];
  scenes: Scene[]; // one shot every ~2 s
  durationSec: number;
  hookSec?: number; // camera shake until this second
  whoosh?: string; // sfx file in public/, played on every scene change
  highlight?: string;
  musicBed?: string;
};

const { fontFamily: anton } = loadFont();
const FONT = `"${anton}", "Impact", "Arial Black", "DejaVu Sans", sans-serif`;
const YELLOW = "#FFE600";

const chunkWords = (words: Word[]): Word[][] => {
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    if (cur.length >= 3 || /[.!?,:]$/.test(w.word)) {
      chunks.push(cur);
      cur = [];
    }
  }
  if (cur.length) chunks.push(cur);
  return chunks;
};

const SceneShot: React.FC<{ scene: Scene; index: number; hookSec: number }> = ({ scene, index, hookSec }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / durationInFrames;
  const zoom = interpolate(t, [0, 1], index % 2 ? [1.22, 1.06] : [1.06, 1.22]); // smooth push in / pull out
  const pan = interpolate(t, [0, 1], index % 2 ? [-40, 40] : [40, -40]);
  const abs = scene.start + frame / fps;
  const shaking = abs < hookSec;
  const sx = shaking ? Math.sin(frame * 2.3) * 9 + Math.sin(frame * 5.1) * 4 : 0;
  const sy = shaking ? Math.cos(frame * 2.9) * 9 + Math.sin(frame * 4.3) * 4 : 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ transform: `translate(${pan + sx}px, ${sy}px) scale(${zoom})` }}>
        <OffthreadVideo src={staticFile(scene.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Captions: React.FC<{ words: Word[]; highlight: string }> = ({ words, highlight }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const now = frame / fps;
  const chunks = React.useMemo(() => chunkWords(words), [words]);
  const idx = chunks.findIndex((c, i) => {
    const next = chunks[i + 1];
    return now >= c[0].start && now < (next ? next[0].start : c[c.length - 1].end + 0.3);
  });
  if (idx < 0) return null;
  const chunk = chunks[idx];
  const pop = spring({ frame: frame - Math.round(chunk[0].start * fps), fps, config: { damping: 11, stiffness: 220 } });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 260 }}>
      <div
        style={{
          transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])})`,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "6px 22px",
          maxWidth: 880,
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 124,
          lineHeight: 1.05,
          textTransform: "uppercase",
          textAlign: "center",
        }}
      >
        {chunk.map((w, i) => {
          const active = now >= w.start && now < w.end + 0.02;
          const wp = spring({ frame: frame - Math.round(w.start * fps), fps, config: { damping: 9, stiffness: 260 } });
          return (
            <span
              key={i}
              style={{
                color: active ? highlight : "#fff",
                transform: `scale(${active ? interpolate(wp, [0, 1], [1, 1.14]) : 1})`,
                WebkitTextStroke: "10px #000",
                paintOrder: "stroke fill",
                textShadow: "0 8px 0 rgba(0,0,0,0.55)",
              }}
            >
              {w.word.replace(/[.,!?:;]+$/, "")}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const ShortTemplate: React.FC<ShortProps> = ({ voice, words, scenes, hookSec = 2, whoosh, highlight = YELLOW, musicBed }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {scenes.map((s, i) => (
        <Sequence key={i} from={Math.round(s.start * fps)} durationInFrames={Math.max(1, Math.round((s.end - s.start) * fps))}>
          <SceneShot scene={s} index={i} hookSec={hookSec} />
          {whoosh && i > 0 ? <Audio src={staticFile(whoosh)} volume={0.55} /> : null}
        </Sequence>
      ))}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)" }} />
      <Captions words={words} highlight={highlight} />
      <Audio src={staticFile(voice)} />
      {musicBed ? <Audio src={staticFile(musicBed)} volume={0.12} /> : null}
    </AbsoluteFill>
  );
};
