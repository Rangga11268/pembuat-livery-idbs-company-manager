import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const GOLD = "#E6CA7A";
const AMBER = "#F4B424";
const CREAM = "#F4F2EC";

interface SyncedLine {
  lrcTime: string;
  startSec: number;
  endSec: number;
  text: string;
  accent?: boolean;
}

// Exact LRC timestamps from lrclib.net for Avenged Sevenfold — "Dear God" (Album: Avenged Sevenfold, 6:33)
// Video clip window: 00:55.18 → 01:15.18 (20.00s exact chorus!)
const CLIP_OFFSET_SEC = 55.18;
const FPS = 60;
const TOTAL_SEC = 20.0;
const TOTAL = Math.round(TOTAL_SEC * FPS); // 1200 frames

const LINES: SyncedLine[] = [
  { lrcTime: "00:55.18", startSec: 55.18, endSec: 61.48, text: "Dear God, the only thing I ask of you", accent: true },
  { lrcTime: "01:01.48", startSec: 61.48, endSec: 64.86, text: "Is to hold her when I'm not around" },
  { lrcTime: "01:04.86", startSec: 64.86, endSec: 68.55, text: "When I'm much too far away", accent: true },
  { lrcTime: "01:08.55", startSec: 68.55, endSec: 75.18, text: "We all need that person who can be true to you" },
];

const RainLayer: React.FC = () => {
  const frame = useCurrentFrame();
  const drops = Array.from({ length: 28 }, (_, i) => {
    const x = ((i * 89) % 1080) - 30;
    const speed = 16 + (i % 5) * 5;
    const y = ((frame * speed + i * 179) % 2100) - 100;
    const h = 44 + (i % 4) * 24;
    return { x, y, h, op: 0.07 + (i % 3) * 0.04 };
  });
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {drops.map((d, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: d.x,
            top: d.y,
            width: 1.5,
            height: d.h,
            background: `linear-gradient(180deg, transparent, ${CREAM})`,
            opacity: d.op,
            transform: "rotate(11deg)",
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

const SyncedPhrase: React.FC<{ line: SyncedLine; durFrames: number }> = ({ line, durFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = line.text.split(" ");

  // Spread word entrances across the first ~48% of the line's real LRC duration
  const revealSpan = Math.max(24, durFrames * 0.48);
  const perWord = revealSpan / Math.max(1, words.length);
  const fadeOut = interpolate(frame, [durFrames - 18, durFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 335,
        left: 72,
        right: 72,
        opacity: fadeOut,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}
    >
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 18,
          fontWeight: 700,
          letterSpacing: 4,
          color: AMBER,
          opacity: 0.72,
          marginBottom: 16,
        }}
      >
        {line.lrcTime.slice(0, 5)}
      </div>
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          columnGap: 14,
          rowGap: 6,
          fontFamily: "DejaVu Serif, Georgia, serif",
          fontStyle: "italic",
          fontSize: 52,
          lineHeight: 1.25,
          color: line.accent ? GOLD : CREAM,
          textAlign: "center",
          textShadow: "0 10px 36px rgba(0,0,0,0.95), 0 0 20px rgba(230,202,122,0.18)",
        }}
      >
        {words.map((w, i) => {
          const s = spring({
            frame: frame - Math.round(i * perWord),
            fps,
            config: { damping: 18, stiffness: 145 },
          });
          return (
            <span
              key={`${w}-${i}`}
              style={{
                display: "inline-block",
                opacity: s,
                transform: `translateY(${interpolate(s, [0, 1], [18, 0])}px)`,
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const DearGodSkyLyric: React.FC = () => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, TOTAL], [1.0, 1.07], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.quad),
  });
  const progress = (frame / TOTAL) * 100;
  const currentSec = CLIP_OFFSET_SEC + frame / FPS;
  const mm = Math.floor(currentSec / 60);
  const ss = Math.floor(currentSec % 60).toString().padStart(2, "0");

  return (
    <AbsoluteFill style={{ backgroundColor: "#030504", overflow: "hidden" }}>
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.22} /></Sequence>

      {/* Single steady rainy DEAR GOD bus photo — 100% unobstructed */}
      <Img
        src={staticFile("assets/gemini_refs/22_rain_dear_god_rear.jpg")}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
          transformOrigin: "50% 72%",
        }}
      />

      {/* Moody storm gradient ONLY in sky above bus */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(4,7,10,0.88) 0%, rgba(4,7,10,0.68) 28%, rgba(4,7,10,0.16) 46%, rgba(4,7,10,0.0) 58%, rgba(4,7,10,0.42) 100%)",
        }}
      />

      <RainLayer />

      {/* Minimal top song header + live song clock (0:55 → 1:15) */}
      <div
        style={{
          position: "absolute",
          top: 196,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 20,
          fontWeight: 800,
          letterSpacing: 4,
          color: `${CREAM}CC`,
          textShadow: "0 4px 16px rgba(0,0,0,0.9)",
        }}
      >
        <span>DEAR GOD • A7X</span>
        <span style={{ color: GOLD }}>{`${mm}:${ss} / 1:15`}</span>
      </div>
      <div
        style={{
          position: "absolute",
          top: 236,
          left: 68,
          right: 68,
          height: 2,
          backgroundColor: "rgba(255,255,255,0.16)",
        }}
      >
        <div style={{ height: "100%", width: `${progress}%`, backgroundColor: GOLD }} />
      </div>

      {/* Exact lrclib.net synced lyrics floating cleanly in the dark sky */}
      {LINES.map((line) => {
        const from = Math.round((line.startSec - CLIP_OFFSET_SEC) * FPS);
        const dur = Math.round((line.endSec - line.startSec) * FPS);
        return (
          <Sequence key={line.lrcTime} from={from} durationInFrames={dur}>
            <SyncedPhrase line={line} durFrames={dur} />
          </Sequence>
        );
      })}

      {/* Minimal bottom tag */}
      <div
        style={{
          position: "absolute",
          bottom: 185,
          left: 0,
          right: 0,
          textAlign: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 5,
          color: `${CREAM}B8`,
          textShadow: "0 4px 14px rgba(0,0,0,0.95)",
        }}
      >
        PO RACHMAN 7X  •  R25-01  •  #7xGank
      </div>
    </AbsoluteFill>
  );
};
