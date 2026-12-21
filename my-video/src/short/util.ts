export const durationSecToFrames = (sec: number, fps: number) => Math.max(1, Math.round(sec * fps));
