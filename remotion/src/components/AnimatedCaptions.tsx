import React from "react";
import { useCurrentFrame, useVideoConfig, spring } from "remotion";
import { ZONES } from "../layout";
import { COLORS, FONTS } from "../styles";

interface Word {
  text: string;
  start: number;
  end: number;
}

interface AnimatedCaptionsProps {
  words: Word[];
  style?: "tiktok" | "highlight" | "pop" | "karaoke";
  maxWordsPerLine?: number;
  fontSize?: number;
  color?: string;
  activeColor?: string;
  glowColor?: string;
}

export const AnimatedCaptions: React.FC<AnimatedCaptionsProps> = ({
  words,
  style = "tiktok",
  maxWordsPerLine = 4,
  fontSize = 28,
  color = "#E6E6E6",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;
  void style;

  let activeIndex = -1;
  for (let i = 0; i < words.length; i++) {
    if (currentTime >= words[i].start && currentTime <= words[i].end) {
      activeIndex = i;
      break;
    }
  }
  if (activeIndex === -1) {
    for (let i = 0; i < words.length; i++) {
      if (currentTime < words[i].start) {
        activeIndex = i;
        break;
      }
    }
  }
  if (activeIndex === -1 && words.length > 0) {
    activeIndex = words.length - 1;
  }

  const windowStart = Math.max(0, activeIndex - Math.floor(maxWordsPerLine / 2));
  const visibleWords = words.slice(windowStart, windowStart + maxWordsPerLine);
  if (visibleWords.length === 0) return null;

  const cursorOn = Math.floor(frame / 8) % 2 === 0;
  const line = visibleWords.map((w) => w.text).join(" ");

  return (
    <div
      style={{
        position: "absolute",
        bottom: ZONES.termBottom,
        right: ZONES.termRight,
        width: ZONES.termWidth,
        zIndex: 5,
        fontFamily: FONTS.mono,
      }}
    >
      <div
        style={{
          background: COLORS.captionBox,
          border: `1px solid ${COLORS.primary}`,
          boxShadow: `0 0 18px ${COLORS.bgGlow}`,
        }}
      >
        <div
          style={{
            padding: "6px 12px",
            borderBottom: `1px solid ${COLORS.primary}55`,
            color: COLORS.primary,
            fontSize: 13,
            letterSpacing: "0.08em",
          }}
        >
          sirsote@clip:~
        </div>
        <div
          style={{
            display: "flex",
            flexWrap: "nowrap",
            alignItems: "center",
            gap: 8,
            padding: "16px 14px",
            overflow: "hidden",
            whiteSpace: "nowrap",
          }}
        >
          <span style={{ color: COLORS.primary, fontWeight: 700, fontSize, flexShrink: 0 }}>$</span>
          {visibleWords.map((word, idx) => {
            const globalIdx = windowStart + idx;
            const isActive = currentTime >= word.start && currentTime <= word.end;
            const isFuture = currentTime < word.start;
            const pop = isActive
              ? spring({
                  frame: frame - word.start * fps,
                  fps,
                  config: { damping: 12, stiffness: 220 },
                  durationInFrames: 7,
                })
              : 0;
            return (
              <span
                key={globalIdx}
                style={{
                  fontSize,
                  fontWeight: isActive ? 700 : 500,
                  color: isActive ? "#FFFFFF" : color,
                  opacity: isFuture ? 0.35 : 1,
                  transform: `scale(${1 + pop * 0.08})`,
                }}
              >
                {word.text}
              </span>
            );
          })}
          <span
            style={{
              width: 10,
              height: 22,
              background: COLORS.primary,
              opacity: cursorOn ? 1 : 0.12,
              flexShrink: 0,
            }}
          />
        </div>
      </div>
      <span style={{ display: "none" }}>{line}</span>
    </div>
  );
};
