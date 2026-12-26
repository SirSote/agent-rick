import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { COLORS } from "../styles";

interface ScanlinesProps {
  opacity?: number;
}

export const Scanlines: React.FC<ScanlinesProps> = ({ opacity = 0.4 }) => {
  const frame = useCurrentFrame();
  const flickerOpacity = 0.03 + Math.sin(frame * 0.5) * 0.01;

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        mixBlendMode: "overlay",
        opacity,
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(57, 255, 20, 0.05) 2px,
            rgba(57, 255, 20, 0.05) 4px
          )`,
          opacity: 0.4,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: COLORS.primary,
          opacity: flickerOpacity,
          mixBlendMode: "color",
        }}
      />
    </AbsoluteFill>
  );
};
