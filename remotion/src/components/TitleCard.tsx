import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
} from "remotion";
import { COLORS, FONTS } from "../styles";

interface TitleCardProps {
  title: string;
  subtitle?: string;
}

/**
 * Animated title card with glitch effect
 */
export const TitleCard: React.FC<TitleCardProps> = ({ title, subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Entrance animation
  const progress = interpolate(frame, [0, fps * 0.5], [0, 1], {
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });

  // Glitch effect at start
  const glitchIntensity = interpolate(
    frame,
    [0, 5, 10, 15],
    [1, 0.5, 0.8, 0],
    { extrapolateRight: "clamp" }
  );

  const glitchX = Math.sin(frame * 10) * glitchIntensity * 10;
  const glitchY = Math.cos(frame * 15) * glitchIntensity * 5;

  // RGB split for glitch
  const rgbSplit = glitchIntensity * 4;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      {/* Glitch layers */}
      {glitchIntensity > 0 && (
        <>
          {/* Red channel offset */}
          <div
            style={{
              position: "absolute",
              transform: `translate(${rgbSplit}px, 0)`,
              opacity: 0.8,
              mixBlendMode: "screen",
            }}
          >
            <TitleText
              title={title}
              color="#FF0000"
              opacity={glitchIntensity}
            />
          </div>

          {/* Blue channel offset */}
          <div
            style={{
              position: "absolute",
              transform: `translate(${-rgbSplit}px, 0)`,
              opacity: 0.8,
              mixBlendMode: "screen",
            }}
          >
            <TitleText
              title={title}
              color="#0000FF"
              opacity={glitchIntensity}
            />
          </div>
        </>
      )}

      {/* Main title */}
      <div
        style={{
          transform: `translate(${glitchX}px, ${glitchY}px)`,
          opacity: progress,
        }}
      >
        <TitleText title={title} color={COLORS.text} />

        {subtitle && (
          <p
            style={{
              fontFamily: FONTS.mono,
              fontSize: 36,
              color: COLORS.primary,
              textAlign: "center",
              marginTop: 20,
              letterSpacing: "0.2em",
              textTransform: "uppercase",
              opacity: interpolate(frame, [fps * 0.3, fps * 0.6], [0, 1], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              }),
            }}
          >
            {subtitle}
          </p>
        )}
      </div>
    </AbsoluteFill>
  );
};

const TitleText: React.FC<{
  title: string;
  color: string;
  opacity?: number;
}> = ({ title, color, opacity = 1 }) => (
  <h1
    style={{
      fontFamily: FONTS.mono,
      fontSize: 84,
      fontWeight: 700,
      color,
      textAlign: "center",
      textShadow: `0 0 30px ${COLORS.glow}, 0 0 60px ${COLORS.glow}`,
      letterSpacing: "-0.02em",
      lineHeight: 1.2,
      maxWidth: 900,
      padding: "0 40px",
      opacity,
    }}
  >
    {title}
  </h1>
);
