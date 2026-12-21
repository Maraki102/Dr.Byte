import { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";

export const FONT = "Anton, Impact, 'Arial Black', sans-serif";

/** Loads the bundled Anton font (OFL licence) before the first frame is drawn. */
export const useAntonFont = () => {
  const [handle] = useState(() => delayRender("font Anton"));
  useEffect(() => {
    const face = new FontFace("Anton", `url(${staticFile("fonts/Anton-Regular.ttf")})`);
    face
      .load()
      .then((f) => {
        document.fonts.add(f);
        continueRender(handle);
      })
      .catch(() => continueRender(handle)); // fall back to Impact / Arial Black
  }, [handle]);
};
