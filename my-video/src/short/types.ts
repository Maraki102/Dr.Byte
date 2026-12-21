export type Word = { word: string; start: number; end: number };

export type ShotSpec = {
  /** file inside public/ (e.g. "slug/shot-00.mp4"); null = designed card (no footage) */
  src: string | null;
  start: number; // seconds
  end: number;
  motion: "in" | "out" | "left" | "right" | "up";
  /** light camera shake - used on the hook */
  shake?: boolean;
  /** big label card at the top of the shot (e.g. "FIX 1") */
  label?: string;
  /** text shown on a designed card when src is null */
  cardText?: string;
};

export type SfxSpec = { src: string; at: number; volume?: number };

export type ShortProps = {
  voice: string; // file inside public/
  durationSec: number;
  words: Word[];
  shots: ShotSpec[];
  sfx: SfxSpec[];
  /** words (lowercase, no punctuation) that get an extra-big pop */
  keywords: string[];
};

export const defaultProps: ShortProps = {
  voice: "",
  durationSec: 3,
  words: [],
  shots: [],
  sfx: [],
  keywords: [],
};
