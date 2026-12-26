import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { ZONES, SAFE } from "../layout";

interface Word {
  text: string;
  start: number;
  end: number;
}

interface SentenceStampProps {
  words: Word[];
  payoff?: boolean;
}

function stampsFromWords(words: Word[]): { text: string; start: number; end: number }[] {
  const out: { text: string; start: number; end: number }[] = [];
  let buf: Word[] = [];
  const flush = () => {
    if (!buf.length) return;
    out.push({
      text: buf.map((x) => x.text).join(" "),
      start: buf[0].start,
      end: buf[buf.length - 1].end,
    });
    buf = [];
  };
  for (const w of words) {
    buf.push(w);
    const dur = w.end - buf[0].start;
    if (/[.!?]$/.test(w.text) || buf.length >= 7 || dur >= 2.3) flush();
  }
  flush();
  return out;
}

export const SentenceStamp: React.FC<SentenceStampProps> = ({ words, payoff = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const sentences = stampsFromWords(words);
  const current =
    sentences.find((s) => t >= s.start && t <= s.end + 0.2) ||
    sentences.find((s) => t < s.start) ||
    sentences[sentences.length - 1];
  if (!current) return null;

  return (
    <div
      style={{
        position: "absolute",
        top: ZONES.headlineTop,
        left: SAFE.side + 8,
        right: SAFE.side + 8,
        textAlign: "center",
        fontFamily: "Space Grotesk, Inter, Helvetica Neue, sans-serif",
        fontSize: payoff ? 58 : 46,
        fontWeight: 800,
        color: payoff ? "#00ff88" : "#FFFFFF",
        lineHeight: 1.15,
        letterSpacing: "-0.03em",
        textShadow: payoff
          ? "0 4px 0 #000, 0 0 28px rgba(0,255,136,0.55)"
          : "0 4px 0 #000, 0 0 18px rgba(0,255,136,0.3)",
        zIndex: 2,
      }}
    >
      {current.text}
    </div>
  );
};
