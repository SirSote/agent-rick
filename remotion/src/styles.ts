/**
 * ZERO - Cybersecurity Influencer Visual Style
 * Matrix-inspired cyber aesthetic
 */

export const COLORS = {
  // Primary palette
  primary: "#00FF41",      // Matrix green
  secondary: "#0D0D0D",    // Deep black
  accent: "#FF3366",       // Hot pink/red
  text: "#FFFFFF",         // Pure white
  textDim: "#808080",      // Dimmed text

  // Background variants
  bgDark: "#000000",       // Pure black
  bgMid: "#0D0D0D",        // Slightly lighter
  bgGlow: "#001100",       // Green-tinted black

  // Effects
  glow: "#00FF41",         // Green glow
  glowPink: "#FF3366",     // Pink glow
  scanline: "rgba(0, 255, 65, 0.03)",
};

export const FONTS = {
  headline: "JetBrains Mono, Fira Code, monospace",
  body: "Inter, system-ui, sans-serif",
  mono: "JetBrains Mono, Fira Code, monospace",
};

export const VIDEO = {
  width: 1080,
  height: 1920,
  fps: 30,
  durationInFrames: 30 * 60, // Default 60 seconds
};

// Animation timing (in frames at 30fps)
export const TIMING = {
  fadeIn: 10,
  fadeOut: 10,
  wordReveal: 3,
  glitchDuration: 5,
  characterBob: 60, // Full bob cycle
};

// Caption styling
export const CAPTION_STYLE = {
  fontSize: 72,
  fontWeight: 700,
  textShadow: `0 0 20px ${COLORS.glow}, 0 0 40px ${COLORS.glow}`,
  letterSpacing: "-0.02em",
};

// Glitch effect keyframes
export const GLITCH_OFFSETS = [
  { x: 2, y: 0 },
  { x: -2, y: 1 },
  { x: 1, y: -1 },
  { x: -1, y: 2 },
  { x: 0, y: -2 },
];
