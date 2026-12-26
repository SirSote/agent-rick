import React from "react";
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { SAFE, ZONES } from "../layout";
import { COLORS, FONTS } from "../styles";

export interface SceneData {
  from?: number;
  to?: number;
  suffix?: string;
  prefix?: string;
  text?: string;
  label?: string;
  nodes?: string[];
  left?: { label: string; value?: string };
  right?: { label: string; value?: string };
  items?: string[];
  reveal_right?: number;
  node_at?: number[];
  count_duration?: number;
}

export interface Scene {
  type: string;
  trigger_word: string;
  trigger_time: number;
  duration: number;
  data: SceneData;
}

const card: React.CSSProperties = {
  background: COLORS.bgCard,
  border: `1px solid ${COLORS.border}`,
  borderRadius: 0,
};

const well: React.CSSProperties = {
  position: "absolute",
  top: ZONES.graphicTop,
  left: 70,
  right: 70,
  height: ZONES.graphicHeight,
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "center",
  zIndex: 3,
};

const useSceneVisibility = (start: number, duration: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const fadeIn = 0.18;
  const fadeOut = 0.3;
  const end = start + duration;
  if (t < start - fadeIn || t > end + fadeOut) return null;
  const opacity = interpolate(
    t,
    [start - fadeIn, start, end, end + fadeOut],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const scale = interpolate(t, [start - fadeIn, start + 0.12], [0.97, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  return { opacity, scale, t };
};

const JpegBlockGrid: React.FC<{ elapsed: number }> = ({ elapsed }) => {
  const drop = Math.max(0, Math.min(1, (elapsed - 0.4) / 2.3));
  const cell = 48;
  const gap = 5;
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(8, 1fr)",
        gap,
        width: 8 * cell + 7 * gap,
        margin: "0 auto 24px",
      }}
    >
      {Array.from({ length: 64 }).map((_, i) => {
        const gone = (i * 17) % 100 < drop * 90;
        return (
          <div
            key={i}
            style={{
              width: cell,
              height: cell,
              background: gone ? COLORS.bgMid : COLORS.primary,
              opacity: gone ? 0.16 : 1,
              boxShadow: gone ? "none" : `0 0 10px ${COLORS.bgGlow}`,
            }}
          />
        );
      })}
    </div>
  );
};

const MassBlocks: React.FC<{ count: number; color: string; revealed: boolean }> = ({
  count,
  color,
  revealed,
}) => {
  const n = Math.min(25, Math.max(1, count));
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(5, 22px)",
        gap: 4,
        opacity: revealed ? 1 : 0.15,
        marginTop: 16,
      }}
    >
      {Array.from({ length: n }).map((_, i) => (
        <div key={i} style={{ width: 22, height: 22, background: color }} />
      ))}
    </div>
  );
};

const FileCompressGraphic: React.FC<{ elapsed: number }> = ({ elapsed }) => {
  const crush = Math.min(1, elapsed / 1.8);
  const rawH = 280;
  const jpegH = 280 - crush * 210;
  return (
    <div style={{ display: "flex", gap: 36, alignItems: "flex-end" }}>
      <div style={{ textAlign: "center" }}>
        <div
          style={{
            width: 220,
            height: rawH,
            border: `1px solid ${COLORS.primary}`,
            background: `repeating-linear-gradient(90deg, ${COLORS.primary}33 0 12px, transparent 12px 24px)`,
            boxShadow: `0 0 18px ${COLORS.bgGlow}`,
          }}
        />
        <div style={{ marginTop: 10, fontFamily: FONTS.mono, color: COLORS.primary, fontSize: 18 }}>RAW 25MB</div>
      </div>
      <div style={{ fontFamily: FONTS.mono, color: COLORS.primary, fontSize: 36, paddingBottom: 40 }}>→</div>
      <div style={{ textAlign: "center" }}>
        <div
          style={{
            width: 220,
            height: jpegH,
            minHeight: 70,
            border: `1px solid ${COLORS.primary}`,
            background: COLORS.primary,
            opacity: 0.85,
            boxShadow: `0 0 22px ${COLORS.primary}`,
          }}
        />
        <div style={{ marginTop: 10, fontFamily: FONTS.mono, color: COLORS.primary, fontSize: 18 }}>JPEG 2MB</div>
      </div>
    </div>
  );
};

const EyesGraphic: React.FC = () => (
  <div style={{ display: "flex", gap: 48 }}>
    {[0, 1].map((i) => (
      <div
        key={i}
        style={{
          width: 160,
          height: 96,
          border: `3px solid ${COLORS.primary}`,
          borderRadius: "50%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          boxShadow: `0 0 20px ${COLORS.bgGlow}`,
        }}
      >
        <div style={{ width: 42, height: 42, borderRadius: "50%", background: COLORS.primary }} />
      </div>
    ))}
  </div>
);

const ChromaGraphic: React.FC<{ elapsed: number }> = ({ elapsed }) => {
  const drop = Math.min(1, elapsed / 1.6);
  return (
    <div style={{ display: "flex", gap: 8, alignItems: "flex-end", height: 220 }}>
      {[1, 0.7, 0.45, 0.85, 0.3, 0.6, 0.2, 0.9].map((h, i) => (
        <div
          key={i}
          style={{
            width: 36,
            height: 220 * h * (1 - drop * 0.7),
            minHeight: 18,
            background: COLORS.primary,
            opacity: 0.35 + h * 0.65,
          }}
        />
      ))}
    </div>
  );
};

const BrainGraphic: React.FC = () => (
  <div style={{ position: "relative", width: 280, height: 280 }}>
    {Array.from({ length: 12 }).map((_, i) => {
      const a = (i / 12) * Math.PI * 2;
      const x = 140 + Math.cos(a) * 110;
      const y = 140 + Math.sin(a) * 110;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: x - 8,
            top: y - 8,
            width: 16,
            height: 16,
            background: COLORS.primary,
            boxShadow: `0 0 12px ${COLORS.primary}`,
          }}
        />
      );
    })}
    <div
      style={{
        position: "absolute",
        inset: 48,
        border: `1px solid ${COLORS.primary}`,
        borderRadius: "50%",
      }}
    />
  </div>
);

export const SceneTitle: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  void scene;
  const elapsed = vis.t - scene.trigger_time;
  return (
    <div style={{ ...well, opacity: vis.opacity, transform: `scale(${vis.scale})` }}>
      <FileCompressGraphic elapsed={elapsed} />
    </div>
  );
};

/** On-screen warning of the topic from frame 1. Not a jpeg graphic. */
export const SceneHook: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  const text = (scene.data.text || "").trim();
  if (!text) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: 210,
        left: 48,
        right: 48,
        zIndex: 6,
        opacity: vis.opacity,
        pointerEvents: "none",
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontFamily: FONTS.headline,
          fontSize: 56,
          fontWeight: 800,
          color: COLORS.text,
          lineHeight: 1.12,
          letterSpacing: "-0.03em",
          textShadow: `0 3px 0 #000, 0 0 22px ${COLORS.bgGlow}`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

export const ScenePayoff: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  return (
    <div
      style={{
        ...well,
        opacity: vis.opacity,
        transform: `scale(${vis.scale})`,
        ...card,
        padding: 36,
        height: "auto",
        minHeight: 280,
        background: "transparent",
        border: "none",
      }}
    >
      <div style={{ display: "flex", gap: 10, marginBottom: 28 }}>
        {Array.from({ length: 10 }).map((_, i) => (
          <div
            key={i}
            style={{
              width: 42,
              height: 42,
              background: i === 9 ? COLORS.primary : COLORS.border,
              boxShadow: i === 9 ? `0 0 16px ${COLORS.primary}` : "none",
            }}
          />
        ))}
      </div>
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 22,
          color: COLORS.primary,
          letterSpacing: "0.08em",
        }}
      >
        10% KEPT  ·  BRAIN FILLS THE REST
      </div>
    </div>
  );
};

export const SceneDiagram: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  const nodes = scene.data.nodes || [];
  const elapsed = vis.t - scene.trigger_time;
  const delays = scene.data.node_at || nodes.map((_, i) => i * 0.35);
  const showGrid = nodes.some((n) => /8x8|block|pixel/i.test(n));
  return (
    <div
      style={{
        ...well,
        opacity: vis.opacity,
      }}
    >
      {showGrid ? <JpegBlockGrid elapsed={elapsed} /> : null}
      <div
        style={{
          display: "flex",
          justifyContent: "center",
          alignItems: "stretch",
          gap: 0,
          flexWrap: "wrap",
        }}
      >
        {nodes.map((node, i) => {
          const shown = elapsed >= (delays[i] ?? i * 0.35) - 0.02;
          return (
            <React.Fragment key={`${node}-${i}`}>
              <div
                style={{
                  ...card,
                  padding: "18px 16px",
                  minWidth: 140,
                  borderColor: shown ? COLORS.primary : COLORS.border,
                  color: shown ? COLORS.primary : COLORS.textDim,
                  fontFamily: FONTS.mono,
                  fontSize: 22,
                  fontWeight: 700,
                  textAlign: "center",
                  opacity: shown ? 1 : 0.35,
                }}
              >
                {node}
              </div>
              {i < nodes.length - 1 && (
                <span
                  style={{
                    color: COLORS.primary,
                    fontSize: 28,
                    alignSelf: "center",
                    padding: "0 8px",
                    fontFamily: FONTS.mono,
                    opacity: shown ? 1 : 0.25,
                  }}
                >
                  →
                </span>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
};

export const SceneCompare: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  const left = scene.data.left || { label: "A" };
  const right = scene.data.right || { label: "B" };
  const revealRight =
    scene.data.reveal_right != null
      ? vis.t >= scene.data.reveal_right - 0.02
      : vis.t >= scene.trigger_time + 0.45;
  const leftN = parseInt(String(left.value || "0"), 10) || 0;
  const rightN = parseInt(String(right.value || "0"), 10) || 0;
  return (
    <div
      style={{
        ...well,
        opacity: vis.opacity,
        transform: `scale(${vis.scale})`,
        flexDirection: "row",
        gap: 20,
        alignItems: "stretch",
      }}
    >
      {[left, right].map((side, idx) => (
        <div
          key={`${side.label}-${idx}`}
          style={{
            flex: 1,
            ...card,
            borderColor: idx === 1 && revealRight ? COLORS.primary : COLORS.border,
            minHeight: 420,
            overflow: "hidden",
            opacity: idx === 1 && !revealRight ? 0.2 : 1,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            padding: 28,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 16,
              color: COLORS.textDim,
              letterSpacing: "0.12em",
              textTransform: "uppercase",
              marginBottom: 12,
            }}
          >
            {idx === 0 ? "01" : "02"} / {side.label}
          </div>
          <div
            style={{
              fontFamily: FONTS.mono,
              color: COLORS.primary,
              fontSize: 64,
              fontWeight: 700,
            }}
          >
            {side.value || side.label}
          </div>
          <MassBlocks
            count={idx === 0 ? leftN || 25 : rightN || 2}
            color={COLORS.primary}
            revealed={idx === 0 || revealRight}
          />
        </div>
      ))}
    </div>
  );
};

export const SceneNote: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  const elapsed = vis.t - scene.trigger_time;
  const text = scene.data.text || "";
  const eyes = /eye/i.test(text);
  const chroma = /chroma/i.test(text);
  const brain = /brain/i.test(text);
  return (
    <div
      style={{
        ...well,
        opacity: vis.opacity,
        transform: `scale(${vis.scale})`,
      }}
    >
      {eyes ? <EyesGraphic /> : chroma ? <ChromaGraphic elapsed={elapsed} /> : brain ? <BrainGraphic /> : <JpegBlockGrid elapsed={elapsed} />}
    </div>
  );
};

export const SceneLogo: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  const frame = useCurrentFrame();
  if (!vis) return null;
  const blink = Math.floor(vis.t * 6) % 2 === 0;
  const elapsed = vis.t - scene.trigger_time;
  const pulse = 0.88 + 0.12 * Math.sin(elapsed * 5.2);
  const ghost = Math.abs(Math.sin(frame / 7)) * 8;
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        opacity: vis.opacity,
        zIndex: 8,
        background: "#000",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          fontFamily: FONTS.mono,
          fontSize: 720,
          fontWeight: 800,
          color: COLORS.primary,
          opacity: 0.14,
          transform: `translateX(-8%) scale(${pulse})`,
          textShadow: `0 0 80px ${COLORS.primary}`,
          pointerEvents: "none",
          lineHeight: 0.8,
        }}
      >
        {">"}
      </div>
      {[-ghost, 0, ghost].map((dx, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            top: "22%",
            fontFamily: FONTS.mono,
            fontSize: 168,
            fontWeight: 800,
            color: COLORS.primary,
            opacity: i === 1 ? 0 : 0.22,
            letterSpacing: "0.04em",
            transform: `translate(${dx}px, ${i === 0 ? -4 : 4}px)`,
            pointerEvents: "none",
          }}
        >
          SIRSOTE
        </div>
      ))}
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 168,
          fontWeight: 800,
          color: COLORS.primary,
          letterSpacing: "0.05em",
          textShadow: `0 0 28px ${COLORS.primary}, 0 0 90px ${COLORS.primary}`,
          zIndex: 2,
          display: "flex",
          alignItems: "center",
          gap: 18,
        }}
      >
        <span style={{ opacity: blink ? 1 : 0.15, fontSize: 188 }}>{">"}</span>
        SIRSOTE
      </div>
      <div
        style={{
          marginTop: 10,
          fontFamily: FONTS.mono,
          fontSize: 28,
          color: COLORS.primary,
          letterSpacing: "0.42em",
          opacity: 0.85,
        }}
      >
        ████████████
      </div>
      <div
        style={{
          marginTop: 28,
          fontFamily: FONTS.mono,
          fontSize: 52,
          fontWeight: 700,
          color: COLORS.primary,
          letterSpacing: "0.22em",
          textTransform: "uppercase",
        }}
      >
        sirsote.com
      </div>
      <div
        style={{
          marginTop: 36,
          fontFamily: FONTS.headline,
          fontSize: 64,
          fontWeight: 800,
          color: COLORS.text,
          letterSpacing: "0.12em",
          textAlign: "center",
          lineHeight: 1.15,
        }}
      >
        FOLLOW
        <br />
        LEARN MORE
      </div>
      <div
        style={{
          marginTop: 32,
          maxWidth: 960,
          fontFamily: FONTS.mono,
          fontSize: 36,
          fontWeight: 700,
          color: COLORS.primary,
          letterSpacing: "0.04em",
          textAlign: "center",
          lineHeight: 1.35,
        }}
      >
        BUILD THIS YOURSELF.
        <br />
        SKIP THE AI SUB STACK.
      </div>
      <div
        style={{
          marginTop: 18,
          fontFamily: FONTS.mono,
          fontSize: 32,
          color: COLORS.text,
          letterSpacing: "0.06em",
          textAlign: "center",
        }}
      >
        ~$100 / MONTH BACK
      </div>
    </div>
  );
};

export const SceneSteps: React.FC<{ scene: Scene }> = ({ scene }) => {
  const vis = useSceneVisibility(scene.trigger_time, scene.duration);
  if (!vis) return null;
  const items = scene.data.items || [];
  const elapsed = vis.t - scene.trigger_time;
  return (
    <div
      style={{
        ...well,
        opacity: vis.opacity,
        justifyContent: "center",
      }}
    >
      {items.map((item, i) => {
        const shown = elapsed > i * 0.45;
        return (
          <div
            key={`${item}-${i}`}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 16,
              marginBottom: 14,
              opacity: shown ? 1 : 0.28,
              ...card,
              padding: "18px 20px",
              borderColor: shown ? COLORS.primary : COLORS.border,
            }}
          >
            <span
              style={{
                width: 48,
                height: 48,
                flexShrink: 0,
                border: `1px solid ${COLORS.primary}`,
                color: COLORS.primary,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 700,
              }}
            >
              {String(i + 1).padStart(2, "0")}
            </span>
            <span
              style={{
                fontFamily: FONTS.headline,
                fontSize: 32,
                fontWeight: 700,
                color: COLORS.text,
              }}
            >
              {item}
            </span>
          </div>
        );
      })}
    </div>
  );
};
