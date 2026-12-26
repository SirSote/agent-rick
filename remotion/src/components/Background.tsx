import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, FONTS } from "../styles";

/** Tight 01 rain packed at glyph width. One node per column. */
export const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const font = 20;
  const lineH = 20;
  const cols = Math.floor(width / font);
  const rows = Math.ceil(height / lineH) + 4;

  return (
    <AbsoluteFill style={{ background: COLORS.bgDark, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          top: "42%",
          left: "50%",
          transform: "translate(-50%, -50%)",
          width: 480,
          height: 480,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${COLORS.bgGlow} 0%, transparent 70%)`,
          filter: "blur(70px)",
        }}
      />
      {Array.from({ length: cols }).map((_, col) => {
        const speed = 1.2 + (col % 5) * 0.18;
        const shift = Math.floor((frame * speed + col * 9) % rows);
        const lines = Array.from({ length: rows }, (__, row) => {
          const r = (row + shift) % rows;
          return (col * 17 + r * 9 + Math.floor(frame / 2)) % 2 === 0 ? "1" : "0";
        });
        return (
          <div
            key={col}
            style={{
              position: "absolute",
              left: col * font,
              top: 0,
              width: font,
              color: COLORS.primary,
              opacity: 0.12,
              fontFamily: FONTS.mono,
              fontSize: font,
              lineHeight: `${lineH}px`,
              letterSpacing: 0,
              whiteSpace: "pre",
              textAlign: "center",
            }}
          >
            {lines.join("\n")}
          </div>
        );
      })}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `repeating-linear-gradient(0deg, transparent, transparent 2px, ${COLORS.scanline} 2px, ${COLORS.scanline} 4px)`,
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `linear-gradient(to top, ${COLORS.bgDark} 0%, transparent 22%)`,
        }}
      />
    </AbsoluteFill>
  );
};
