import {
  AbsoluteFill,
  Audio,
  Sequence,
  useCurrentFrame,
  useVideoConfig,
  staticFile,
} from "remotion";
import { Background } from "./components/Background";
import { Captions } from "./components/Captions";
import { Scanlines } from "./components/Scanlines";
import { COLORS } from "./styles";

export interface Word {
  text: string;
  start: number;
  end: number;
}

export interface Scene {
  type: "title" | "counter" | "diagram" | "compare" | "steps" | "text";
  text?: string;
  triggerWord?: string;
  startTime?: number;
  endTime?: number;
  data?: Record<string, unknown>;
}

export interface ZeroVideoProps {
  audioUrl?: string;
  words?: Word[];
  scenes?: Scene[];
}

export const ZeroVideo: React.FC<ZeroVideoProps> = ({
  audioUrl = "",
  words = [],
  scenes = [],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.bgDark,
      }}
    >
      {/* Animated background */}
      <Background />

      {/* Scanlines overlay */}
      <Scanlines />

      {/* Word-by-word captions */}
      {words.length > 0 && <Captions words={words} />}

      {/* Audio track */}
      {audioUrl && <Audio src={staticFile(audioUrl)} />}
    </AbsoluteFill>
  );
};
