import { Composition } from "remotion";
import { ZeroVideo } from "./Video";
import { VIDEO } from "./styles";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ZeroVideo"
        component={ZeroVideo}
        durationInFrames={VIDEO.durationInFrames}
        fps={VIDEO.fps}
        width={VIDEO.width}
        height={VIDEO.height}
        defaultProps={{
          audioUrl: "",
          words: [] as { text: string; start: number; end: number }[],
          scenes: [] as { type: string; text?: string }[],
        }}
      />
    </>
  );
};
