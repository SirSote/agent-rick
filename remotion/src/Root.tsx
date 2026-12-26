import { Composition } from "remotion";
import { RickVideo } from "./RickVideo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="RickVideo"
        component={RickVideo}
        durationInFrames={30 * 60}  // Default 60 seconds, overridden by render
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          audioUrl: "audio.wav",
          words: [] as { text: string; start: number; end: number }[],
          scenes: [] as any[],
          showCharacter: true,
          showScanlines: true,
          captionStyle: "tiktok" as const,
          musicUrl: "music/bed.wav",
          sfxHitUrl: "sfx/hit.wav",
          story: "lab" as const,
        }}
      />
      <Composition
        id="RickVideoFeed"
        component={RickVideo}
        durationInFrames={30 * 60}
        fps={30}
        width={1080}
        height={1350}
        defaultProps={{
          audioUrl: "audio.wav",
          words: [] as { text: string; start: number; end: number }[],
          scenes: [] as any[],
          showCharacter: true,
          showScanlines: true,
          captionStyle: "tiktok" as const,
          musicUrl: "music/bed.wav",
          sfxHitUrl: "sfx/hit.wav",
          story: "lab" as const,
        }}
      />
      <Composition
        id="RickVideoSquare"
        component={RickVideo}
        durationInFrames={30 * 60}
        fps={30}
        width={1080}
        height={1080}
        defaultProps={{
          audioUrl: "audio.wav",
          words: [] as { text: string; start: number; end: number }[],
          scenes: [] as any[],
          showCharacter: true,
          showScanlines: true,
          captionStyle: "tiktok" as const,
          musicUrl: "music/bed.wav",
          sfxHitUrl: "sfx/hit.wav",
          story: "lab" as const,
        }}
      />
    </>
  );
};
