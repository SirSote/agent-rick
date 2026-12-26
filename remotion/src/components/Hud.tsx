import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { COLORS, TIMING } from "../styles";
import { layoutFor } from "../layout";
import type { Scene } from "./SceneOverlays";

const Bracket: React.FC<{ rot: number; top: number; left?: number; right?: number }> = ({
  rot,
  top,
  left,
  right,
}) => (
  <div
    style={{
      position: "absolute",
      top,
      left,
      right,
      width: 42,
      height: 42,
      borderLeft: `2px solid ${COLORS.primary}`,
      borderTop: `2px solid ${COLORS.primary}`,
      opacity: 0.65,
      transform: `rotate(${rot}deg)`,
      pointerEvents: "none",
    }}
  />
);

export const Hud: React.FC<{ scenes: Scene[]; logoLive: boolean }> = ({
  scenes,
  logoLive,
}) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const SAFE = layoutFor(width, height).SAFE;
  const t = frame / fps;
  const escalate = Math.max(0, Math.min(1, (t - TIMING.setupEnd) / 18));
  const cut = scenes.find((s) => Math.abs(t - s.trigger_time) < 0.14 && s.type !== "title");
  const glitch = Boolean(cut);
  const wipe = cut
    ? interpolate(t, [cut.trigger_time, cut.trigger_time + 0.22], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  if (logoLive) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 7 }}>
      <Bracket rot={0} top={SAFE.top} left={18} />
      <Bracket rot={90} top={SAFE.top} right={18} />
      <Bracket rot={180} top={height - SAFE.bottom - 28} right={18} />

      <div
        style={{
          position: "absolute",
          top: 108,
          left: 0,
          width: `${wipe * 100}%`,
          height: 2,
          background: COLORS.primary,
          boxShadow: `0 0 12px ${COLORS.primary}`,
          opacity: glitch ? 1 : 0.12,
        }}
      />

      {glitch ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(90deg, ${COLORS.primary}22, transparent 45%)`,
            mixBlendMode: "screen",
            opacity: 0.45,
            transform: `translateX(${(frame % 3) * 3 - 3}px)`,
          }}
        />
      ) : null}

      <div
        style={{
          position: "absolute",
          inset: 0,
          boxShadow: `inset 0 0 ${90 + escalate * 80}px ${COLORS.primary}33`,
        }}
      />
    </AbsoluteFill>
  );
};
