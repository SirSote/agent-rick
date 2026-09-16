import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  Easing,
} from "remotion";
import { COLORS, FONTS } from "../styles";

interface CounterProps {
  from: number;
  to: number;
  suffix?: string;
  prefix?: string;
  label?: string;
  decimals?: number;
}

/**
 * Animated counter with cyber styling
 */
export const Counter: React.FC<CounterProps> = ({
  from,
  to,
  suffix = "",
  prefix = "",
  label,
  decimals = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Animate over 80% of the duration
  const animationDuration = durationInFrames * 0.8;

  const value = interpolate(
    frame,
    [fps * 0.3, animationDuration],
    [from, to],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    }
  );

  // Format number
  const displayValue = decimals > 0
    ? value.toFixed(decimals)
    : Math.round(value).toLocaleString();

  // Glow pulse at completion
  const isComplete = frame >= animationDuration;
  const pulseIntensity = isComplete
    ? interpolate(
        (frame - animationDuration) % fps,
        [0, fps * 0.5, fps],
        [1, 1.5, 1]
      )
    : 1;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
        }}
      >
        {/* Counter value */}
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 180,
            fontWeight: 700,
            color: COLORS.primary,
            textShadow: `
              0 0 ${20 * pulseIntensity}px ${COLORS.glow},
              0 0 ${40 * pulseIntensity}px ${COLORS.glow},
              0 0 ${80 * pulseIntensity}px ${COLORS.glow}
            `,
            letterSpacing: "-0.05em",
          }}
        >
          {prefix}{displayValue}{suffix}
        </div>

        {/* Label */}
        {label && (
          <p
            style={{
              fontFamily: FONTS.mono,
              fontSize: 48,
              color: COLORS.text,
              textTransform: "uppercase",
              letterSpacing: "0.2em",
              opacity: interpolate(frame, [0, fps * 0.5], [0, 1], {
                extrapolateRight: "clamp",
              }),
            }}
          >
            {label}
          </p>
        )}
      </div>

      {/* Progress bar */}
      <div
        style={{
          position: "absolute",
          bottom: 300,
          left: "10%",
          right: "10%",
          height: 8,
          backgroundColor: COLORS.bgMid,
          borderRadius: 4,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${((value - from) / (to - from)) * 100}%`,
            backgroundColor: COLORS.primary,
            boxShadow: `0 0 20px ${COLORS.glow}`,
            borderRadius: 4,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
