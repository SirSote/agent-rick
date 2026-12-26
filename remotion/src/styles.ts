/**
 * SirSote reel palette: black + #39FF14 only.
 */
export const COLORS = {
  primary: "#39FF14",
  secondary: "#0a0a0a",
  accent: "#39FF14",
  cyan: "#39FF14",
  text: "#EDEDED",
  textDim: "#A8A8A8",
  bgDark: "#000000",
  bgMid: "#0a0a0a",
  bgCard: "rgba(8, 12, 8, 0.92)",
  bgGlow: "#39FF1433",
  border: "#1f3d18",
  glow: "#39FF14",
  glowPink: "#39FF14",
  scanline: "rgba(57, 255, 20, 0.05)",
  captionBox: "rgba(0, 0, 0, 0.82)",
};

export const FONTS = {
  headline: "Space Grotesk, Inter, system-ui, sans-serif",
  body: "Space Grotesk, Inter, system-ui, sans-serif",
  mono: "JetBrains Mono, ui-monospace, Consolas, monospace",
};

export const VIDEO = {
  width: 1080,
  height: 1920,
  fps: 30,
  durationInFrames: 30 * 60,
};

export const TIMING = {
  fadeIn: 10,
  fadeOut: 10,
  wordReveal: 3,
  glitchDuration: 5,
  characterBob: 60,
  hookEnd: 3,
  setupEnd: 15,
  escalateEnd: 45,
};

export const CAPTION_STYLE = {
  fontSize: 40,
  fontWeight: 700,
  textShadow: `0 0 16px ${COLORS.glow}`,
  letterSpacing: "0.01em",
};

export const GLITCH_OFFSETS = [
  { x: 3, y: 0 },
  { x: -3, y: 1 },
  { x: 2, y: -1 },
  { x: -1, y: 2 },
  { x: 0, y: -2 },
];
