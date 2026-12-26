import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { ZONES } from "../layout";
import { COLORS, FONTS } from "../styles";

interface CounterProps {
  from: number;
  to: number;
  startTime: number;
  duration?: number;
  suffix?: string;
  prefix?: string;
  label?: string;
  fontSize?: number;
  color?: string;
}

export const AnimatedCounter: React.FC<CounterProps> = ({
  from,
  to,
  startTime,
  duration = 1.5,
  suffix = "",
  prefix = "",
  label = "",
  fontSize = 176,
  color = COLORS.primary,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;
  const countFor = Math.min(1.15, Math.max(0.7, duration * 0.22));

  if (currentTime < startTime - 0.5) return null;
  if (currentTime > startTime + duration + 0.45) return null;

  const progress = interpolate(
    currentTime,
    [startTime, startTime + countFor],
    [0, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    }
  );
  const currentValue = Math.round(from + (to - from) * progress);
  const scale = interpolate(
    currentTime,
    [startTime - 0.3, startTime, startTime + 0.2],
    [0, 1.08, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(2)),
    }
  );
  const opacity = interpolate(
    currentTime,
    [startTime - 0.3, startTime, startTime + duration, startTime + duration + 0.4],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const glowIntensity = interpolate(progress, [0, 0.5, 1], [0, 1, 0.5]);

  return (
    <div
      style={{
        position: "absolute",
        top: ZONES.graphicTop,
        left: 70,
        right: 70,
        height: ZONES.graphicHeight,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
        opacity,
        transform: `scale(${scale})`,
        background: COLORS.bgCard,
        border: `1px solid ${COLORS.border}`,
        padding: "48px 24px 40px",
        zIndex: 3,
      }}
    >
      <span
        style={{
          fontFamily: FONTS.mono,
          color: COLORS.primary,
          fontSize: 18,
          letterSpacing: "0.12em",
          textTransform: "uppercase",
          marginBottom: 12,
        }}
      >
        {"$ watch --stat LOSS"}
      </span>
      <span
        style={{
          fontFamily: FONTS.headline,
          fontSize,
          fontWeight: 700,
          color,
          textShadow: `0 0 ${30 * glowIntensity}px ${color}, 0 0 ${60 * glowIntensity}px ${color}80`,
          letterSpacing: "-0.05em",
        }}
      >
        {prefix}
        {currentValue}
        {suffix}
      </span>
      <div
        style={{
          marginTop: 28,
          width: "72%",
          height: 10,
          background: COLORS.border,
        }}
      >
        <div
          style={{
            width: `${Math.max(4, (currentValue / Math.max(to, 1)) * 100)}%`,
            height: "100%",
            background: color,
          }}
        />
      </div>
      {label ? (
        <span
          style={{
            marginTop: 8,
            fontFamily: FONTS.mono,
            fontSize: 28,
            fontWeight: 700,
            color: "#FFFFFF",
            letterSpacing: "0.04em",
            textTransform: "uppercase",
          }}
        >
          {label}
        </span>
      ) : null}
    </div>
  );
};
