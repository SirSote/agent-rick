import React from "react";
import { continueRender, delayRender, staticFile } from "remotion";

const FACES: { family: string; file: string; weight: string }[] = [
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk.ttf", weight: "400" },
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk.ttf", weight: "500" },
  { family: "Space Grotesk", file: "fonts/SpaceGrotesk.ttf", weight: "700" },
  { family: "Inter", file: "fonts/Inter-Regular.ttf", weight: "400" },
  { family: "Inter", file: "fonts/Inter-Bold.ttf", weight: "700" },
  { family: "JetBrains Mono", file: "fonts/JetBrainsMono-Regular.ttf", weight: "400" },
  { family: "JetBrains Mono", file: "fonts/JetBrainsMono-Bold.ttf", weight: "700" },
];

let loaded = false;
let handle: number | null = null;

export const ensureFonts = () => {
  if (typeof document === "undefined" || loaded) return;
  if (handle !== null) return;
  handle = delayRender("sote-fonts");
  Promise.all(
    FACES.map((f) => {
      const face = new FontFace(f.family, `url(${staticFile(f.file)})`, {
        weight: f.weight,
        style: "normal",
      });
      return face.load().then((ready) => document.fonts.add(ready));
    })
  )
    .then(() => {
      loaded = true;
      if (handle !== null) continueRender(handle);
    })
    .catch((err) => {
      console.warn("Font load failed, falling back to system", err);
      if (handle !== null) continueRender(handle);
    });
};

export const Fonts: React.FC = () => {
  ensureFonts();
  return null;
};
