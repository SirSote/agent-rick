import React from "react";
import { useCurrentFrame, useVideoConfig, Img, staticFile } from "remotion";
import { COLORS } from "../styles";
import { layoutFor } from "../layout";

interface Word {
  text: string;
  start: number;
  end: number;
}

interface CharacterProps {
  position?: "bottom-right" | "bottom-left" | "bottom-center";
  size?: number;
  words?: Word[];
}

export const RickCharacter: React.FC<CharacterProps> = ({
  position = "bottom-center",
  size,
  words = [],
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const FACE = layoutFor(width, height).FACE;
  size = size ?? FACE.size;
  const t = frame / fps;
  const word = words.find((w) => t >= w.start && t <= w.end);
  const speaking = Boolean(word);
  const local = word ? (t - word.start) / Math.max(0.05, word.end - word.start) : 0;
  const pulse = speaking ? 0.35 + 0.65 * Math.sin(local * Math.PI) : 0.22;
  const ring = speaking ? 28 + local * 36 : 22;

  const positionStyles: React.CSSProperties = {
    position: "absolute",
    bottom: FACE.bottom,
    width: size,
    height: size,
    pointerEvents: "none",
    zIndex: 6,
  };

  if (position === "bottom-right") {
    positionStyles.right = 8;
  } else if (position === "bottom-left") {
    positionStyles.left = FACE.left;
  } else {
    positionStyles.left = "50%";
    positionStyles.marginLeft = -size / 2;
  }

  return (
    <div style={positionStyles}>
      <div
        style={{
          position: "absolute",
          inset: -36,
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(0,0,0,0.5) 38%, transparent 74%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: -14,
          borderRadius: "50%",
          border: `3px solid ${COLORS.primary}`,
          opacity: speaking ? 1 : 0.7,
          transform: `scale(${0.94 + pulse * 0.1})`,
          boxShadow: `0 0 ${ring}px ${COLORS.primary}, 0 0 ${ring * 2.4}px ${COLORS.primary}, 0 0 ${ring * 4}px ${COLORS.bgGlow}`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: -40,
          borderRadius: "50%",
          border: `1px solid ${COLORS.primary}`,
          opacity: speaking ? 0.35 * (1 - local) : 0,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: "50%",
          overflow: "hidden",
          background: "#050505",
          boxShadow: `inset 0 0 40px #000, 0 0 48px ${COLORS.primary}99, 0 -18px 50px ${COLORS.bgGlow}`,
        }}
      >
        <Img
          src={staticFile("zero.png")}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition: "center top",
            filter: `drop-shadow(0 0 ${8 + pulse * 24}px ${COLORS.primary}) brightness(${1 + pulse * 0.2})`,
          }}
        />
      </div>
    </div>
  );
};
