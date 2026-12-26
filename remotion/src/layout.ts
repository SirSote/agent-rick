/** 9:16 Reels / TikTok / Shorts — webcam left, terminal right, graphics top-center. */
export const SAFE = {
  top: 140,
  bottom: 280,
  side: 40,
  characterWidth: 560,
};

export const FACE = {
  size: 760,
  left: 8,
  bottom: 4,
  overlap: 72,
};

export const ZONES = {
  brandTop: 120,
  headlineTop: 118,
  graphicTop: 118,
  graphicHeight: 980,
  termBottom: 72,
  termWidth: 468,
  termRight: 28,
  captionOnGraphic: 0,
  captionBottom: SAFE.bottom + 16,
};

/** Native 4:5 Instagram feed (1080×1350) — full-bleed, no side bars. */
export type FrameLayout = {
  FACE: typeof FACE;
  SAFE: typeof SAFE;
  ZONES: typeof ZONES;
  brandSize: number;
  caretSize: number;
  brandInsetLeft: number;
  brandInsetRight: number;
  terminalTop: number;
  titleBarH: number;
  termFont: number;
  termLine: number;
};

export function layoutFor(width: number, height: number): FrameLayout {
  if (height <= 1100) {
    return {
      FACE: { size: 430, left: 8, bottom: 4, overlap: 64 },
      SAFE: { top: 52, bottom: 96, side: 20, characterWidth: 430 },
      ZONES: {
        brandTop: 8,
        headlineTop: 64,
        graphicTop: 64,
        graphicHeight: 480,
        termBottom: 36,
        termWidth: 468,
        termRight: 16,
        captionOnGraphic: 0,
        captionBottom: 112,
      },
      brandSize: 52,
      caretSize: 56,
      brandInsetLeft: 280,
      brandInsetRight: 96,
      terminalTop: 68,
      titleBarH: 34,
      termFont: 22,
      termLine: 28,
    };
  }
  if (height <= 1400) {
    return {
      FACE: { size: 540, left: 8, bottom: 4, overlap: 72 },
      SAFE: { top: 72, bottom: 140, side: 28, characterWidth: 540 },
      ZONES: {
        brandTop: 12,
        headlineTop: 86,
        graphicTop: 86,
        graphicHeight: 640,
        termBottom: 48,
        termWidth: 468,
        termRight: 20,
        captionOnGraphic: 0,
        captionBottom: 156,
      },
      brandSize: 70,
      caretSize: 76,
      brandInsetLeft: 300,
      brandInsetRight: 108,
      terminalTop: 96,
      titleBarH: 38,
      termFont: 26,
      termLine: 34,
    };
  }
  return {
    FACE,
    SAFE,
    ZONES,
    brandSize: 88,
    caretSize: 96,
    // Lower, centered. Do not also shove it right.
    brandInsetLeft: 80,
    brandInsetRight: 80,
    terminalTop: 224,
    titleBarH: 42,
    termFont: 30,
    termLine: 40,
  };
}
