import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { TerminalWindow } from "./components/TerminalWindow";
import { RickCharacter } from "./components/RickCharacter";
import { Scanlines } from "./components/Scanlines";
import { Background } from "./components/Background";
import { Fonts } from "./components/Fonts";
import { BrandMark } from "./components/BrandMark";
import { Hud } from "./components/Hud";
import { Scene, SceneLogo } from "./components/SceneOverlays";

interface Word {
  text: string;
  start: number;
  end: number;
}

interface RickVideoProps {
  audioUrl: string;
  words: Word[];
  scenes?: Scene[];
  showCharacter?: boolean;
  showScanlines?: boolean;
  captionStyle?: "tiktok" | "highlight" | "pop";
  musicUrl?: string;
  labKey?: string;
}

const logoCover = (s: Scene, t: number) =>
  s.type === "logo" && t >= s.trigger_time - 0.28 && t <= s.trigger_time + s.duration + 0.3;

export const RickVideo: React.FC<RickVideoProps> = ({
  audioUrl,
  words,
  scenes = [],
  showCharacter = true,
  showScanlines = true,
  captionStyle = "tiktok",
  musicUrl = "",
  sfxHitUrl = "",
  labKey = "lab",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;
  const logoLive = scenes.some((s) => logoCover(s, currentTime));
  void captionStyle;

  return (
    <AbsoluteFill>
      <Fonts />
      <Background />
      {!logoLive && <BrandMark />}
      <Hud scenes={scenes} logoLive={logoLive} />
      {audioUrl ? <Audio src={staticFile(audioUrl)} volume={1} /> : null}
      {musicUrl ? (
        <Audio src={staticFile(musicUrl)} volume={0.11} loop />
      ) : null}

      {!logoLive && <TerminalWindow words={words} scenes={scenes} labKey={labKey} />}

      {scenes.map((scene, idx) => {
        if (scene.type === "logo") return <SceneLogo key={idx} scene={scene} />;
        return null;
      })}

      {sfxHitUrl
        ? scenes
            .filter((s) => !["title", "payoff", "logo"].includes(s.type))
            .map((scene, idx) => {
              const from = Math.max(0, Math.round(scene.trigger_time * fps));
              return (
                <Sequence key={`sfx-${idx}`} from={from} durationInFrames={18} layout="none">
                  <Audio src={staticFile(sfxHitUrl)} volume={0.42} />
                </Sequence>
              );
            })
        : null}

      {showCharacter && !logoLive && (
        <RickCharacter position="bottom-center" words={words} />
      )}

      {showScanlines && <Scanlines opacity={0.12} />}

      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(ellipse at center, transparent 48%, rgba(0,0,0,0.55) 100%)",
          boxShadow: "inset 0 0 180px rgba(57, 255, 20, 0.22)",
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
