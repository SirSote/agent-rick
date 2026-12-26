import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONTS } from "../styles";
import { layoutFor } from "../layout";

/** Header is lower (under IG username), centered — not shoved right. */
export const BrandMark: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const L = layoutFor(width, height);
  const blink = Math.floor(frame / 15) % 2 === 0;
  return (
    <div
      style={{
        position: "absolute",
        top: L.ZONES.brandTop,
        left: L.brandInsetLeft,
        right: L.brandInsetRight,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 8,
        fontFamily: FONTS.mono,
        fontSize: L.brandSize,
        fontWeight: 800,
        color: COLORS.primary,
        letterSpacing: "0.16em",
        textShadow: `0 0 36px ${COLORS.primary}`,
        pointerEvents: "none",
      }}
    >
      <span style={{ opacity: blink ? 1 : 0.2, marginRight: 16, fontSize: L.caretSize }}>{">"}</span>
      SIRSOTE
    </div>
  );
};
