import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { COLORS, FONTS, CAPTION_STYLE } from "../styles";
import { Word } from "../Video";

interface CaptionsProps {
  words: Word[];
  wordsPerLine?: number;
}

interface WordGroup {
  words: Word[];
  startTime: number;
  endTime: number;
}

/**
 * Word-by-word animated captions with glow effect
 */
export const Captions: React.FC<CaptionsProps> = ({
  words,
  wordsPerLine = 4,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;

  // Group words into display chunks
  const groups: WordGroup[] = [];
  let currentGroup: Word[] = [];

  for (const word of words) {
    currentGroup.push(word);

    // Break on punctuation or word limit
    const shouldBreak =
      currentGroup.length >= wordsPerLine ||
      word.text.match(/[.!?,]$/);

    if (shouldBreak && currentGroup.length > 0) {
      groups.push({
        words: [...currentGroup],
        startTime: currentGroup[0].start,
        endTime: currentGroup[currentGroup.length - 1].end + 0.3,
      });
      currentGroup = [];
    }
  }

  // Don't forget remaining words
  if (currentGroup.length > 0) {
    groups.push({
      words: currentGroup,
      startTime: currentGroup[0].start,
      endTime: currentGroup[currentGroup.length - 1].end + 0.3,
    });
  }

  // Find active group
  const activeGroup = groups.find(
    (g) => currentTime >= g.startTime && currentTime <= g.endTime
  );

  if (!activeGroup) {
    return null;
  }

  // Calculate group animation
  const groupProgress = interpolate(
    currentTime,
    [activeGroup.startTime, activeGroup.startTime + 0.1],
    [0, 1],
    { extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: 200,
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "0.3em",
          maxWidth: "90%",
          opacity: groupProgress,
          transform: `translateY(${(1 - groupProgress) * 20}px)`,
        }}
      >
        {activeGroup.words.map((word, index) => (
          <WordSpan
            key={`${word.start}-${index}`}
            word={word}
            currentTime={currentTime}
            fps={fps}
          />
        ))}
      </div>
    </AbsoluteFill>
  );
};

interface WordSpanProps {
  word: Word;
  currentTime: number;
  fps: number;
}

const WordSpan: React.FC<WordSpanProps> = ({ word, currentTime, fps }) => {
  const isActive = currentTime >= word.start && currentTime <= word.end;
  const isPast = currentTime > word.end;
  const isFuture = currentTime < word.start;

  // Pop-in animation when word becomes active
  const activeProgress = interpolate(
    currentTime,
    [word.start, word.start + 0.1],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const scale = isActive
    ? interpolate(activeProgress, [0, 1], [1.1, 1])
    : 1;

  // Color states
  const color = isActive
    ? COLORS.primary
    : isPast
    ? COLORS.text
    : COLORS.textDim;

  // Glow effect for active word
  const glowOpacity = isActive ? 1 : 0;

  return (
    <span
      style={{
        fontFamily: FONTS.mono,
        fontSize: CAPTION_STYLE.fontSize,
        fontWeight: CAPTION_STYLE.fontWeight,
        color,
        textShadow: isActive
          ? `0 0 20px ${COLORS.glow}, 0 0 40px ${COLORS.glow}, 0 0 60px ${COLORS.glow}`
          : `2px 2px 4px rgba(0,0,0,0.8)`,
        transform: `scale(${scale})`,
        transition: "color 0.1s",
        letterSpacing: CAPTION_STYLE.letterSpacing,
      }}
    >
      {word.text}
    </span>
  );
};
