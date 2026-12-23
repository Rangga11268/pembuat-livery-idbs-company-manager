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
const CRIMSON = "#CC1826";
const CREAM = "#F4F2EC";

interface LyricShot {
  src: string;
  from: number;
  dur: number;
  label: string;
  line1: string;
  line2?: string;
  sub?: string;
  dir: 1 | -1;
  isTitle?: boolean;
  isOutro?: boolean;
}

const TOTAL = 1200; // 20s @ 60fps

const SHOTS: LyricShot[] = [
  {
    src: "assets/gemini_refs/04_dear_god_hero.jpg",
    from: 0,
    dur: 210,
    label: "R25-01 • SPECIAL EDITION",
    line1: "DEAR GOD",
    sub: "BANDUNG – DEMAK  •  AVENGED SEVENFOLD",
    dir: 1,
    isTitle: true,
  },
  {
    src: "assets/gemini_refs/27_dear_god_obsidian_side.jpg",
    from: 210,
    dur: 240,
    label: "01 / OBSIDIAN GOLD",
    line1: "A lonely road,",
    line2: "crossing another cold state line.",
    dir: -1,
  },
  {
    src: "assets/gemini_refs/18_rain_rear_wake_up_alone.jpg",
    from: 450,
    dur: 270,
    label: "02 / MIDNIGHT RAIN",
    line1: "Nothing is harder",
    line2: "than to wake up all alone.",
    dir: 1,
  },
  {
    src: "assets/gemini_refs/22_rain_dear_god_rear.jpg",
    from: 720,
    dur: 270,
    label: "03 / REAR GLASS",
    line1: "Dear God, the only thing",
    line2: "I ask of you...",
    sub: "— AVENGED SEVENFOLD",
    dir: -1,
  },
  {
    src: "assets/gemini_refs/06_garasi_bandung_drone.jpg",
    from: 990,
    dur: 210,
    label: "GARASI BANDUNG",
    line1: "R25-01 • DEAR GOD",
    sub: "PO RACHMAN 7X  •  #7xGank",
    dir: 1,
    isOutro: true,
  },
];

// Gentle animated diagonal rain streaks overlay for cohesive midnight mood
const RainLayer: React.FC = () => {
  const frame = useCurrentFrame();
  const drops = Array.from({ length: 24 }, (_, i) => {
    const x = ((i * 97) % 1080) - 40;
    const speed = 18 + (i % 5) * 6;
    const y = ((frame * speed + i * 193) % 2100) - 120;
    const h = 48 + (i % 4) * 26;
    return { x, y, h, op: 0.06 + (i % 3) * 0.04 };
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
            transform: "rotate(12deg)",
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

// Word-by-word kinetic lyric reveal
const KineticLine: React.FC<{
  text: string;
  startFrame: number;
  color: string;
  fontSize: number;
  italic?: boolean;
}> = ({ text, startFrame, color, fontSize, italic = true }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  return (
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        columnGap: 14,
        rowGap: 4,
        fontFamily: "DejaVu Serif, Georgia, serif",
        fontStyle: italic ? "italic" : "normal",
        fontWeight: italic ? 400 : 700,
        fontSize,
        lineHeight: 1.18,
        color,
        textAlign: "center",
        textShadow: "0 10px 36px rgba(0,0,0,0.95)",
      }}
    >
      {words.map((w, i) => {
        const p = spring({
          frame: frame - (startFrame + i * 7),
          fps,
          config: { damping: 16, stiffness: 150 },
        });
        return (
          <span
            key={`${w}-${i}`}
            style={{
              display: "inline-block",
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [24, 0])}px)`,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

const ShotView: React.FC<{ s: LyricShot; index: number }> = ({ s, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const wipe = interpolate(frame, [0, 22], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const clipPath =
    index === 0
      ? "none"
      : s.dir === 1
      ? `polygon(0% 0%, ${wipe + 16}% 0%, ${wipe - 8}% 100%, 0% 100%)`
      : `polygon(${100 - wipe - 16}% 0%, 100% 0%, 100% 100%, ${100 - wipe + 8}% 100%)`;

  const scale = interpolate(frame, [0, s.dur], [1.03, 1.13], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const panY = interpolate(frame, [0, s.dur], [0, -20], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const badgeIn = spring({ frame: frame - 6, fps, config: { damping: 16, stiffness: 180 } });
  const subIn = spring({ frame: frame - 48, fps, config: { damping: 16, stiffness: 140 } });

  return (
    <AbsoluteFill style={{ clipPath, overflow: "hidden", backgroundColor: "#030504" }}>
      <Img
        src={staticFile(s.src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translateY(${panY}px)`,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(3,5,4,0.72) 0%, rgba(3,5,4,0.12) 28%, rgba(3,5,4,0.14) 58%, rgba(3,5,4,0.92) 100%)",
        }}
      />
      {index > 0 && frame < 6 && (
        <AbsoluteFill style={{ backgroundColor: GOLD, opacity: interpolate(frame, [0, 6], [0.18, 0]) }} />
      )}

      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          padding: "0 72px 290px 72px",
        }}
      >
        <div
          style={{
            padding: "7px 24px",
            borderRadius: 999,
            backgroundColor: s.isTitle || s.isOutro ? CRIMSON : "rgba(0,0,0,0.55)",
            border: `1.5px solid ${GOLD}`,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 19,
            fontWeight: 800,
            letterSpacing: 4,
            color: s.isTitle || s.isOutro ? CREAM : GOLD,
            marginBottom: 20,
            opacity: badgeIn,
          }}
        >
          {s.label}
        </div>

        {s.isTitle || s.isOutro ? (
          <KineticLine text={s.line1} startFrame={12} color={GOLD} fontSize={s.isTitle ? 92 : 66} italic={false} />
        ) : (
          <>
            <KineticLine text={s.line1} startFrame={14} color={CREAM} fontSize={50} />
            {s.line2 && (
              <div style={{ marginTop: 8 }}>
                <KineticLine text={s.line2} startFrame={40} color={GOLD} fontSize={48} />
              </div>
            )}
          </>
        )}

        {s.sub && (
          <div
            style={{
              marginTop: 22,
              fontFamily: "DejaVu Sans, Arial, sans-serif",
              fontSize: 22,
              fontWeight: 700,
              letterSpacing: 4,
              color: AMBER,
              opacity: s.isTitle || s.isOutro ? badgeIn : subIn,
              textAlign: "center",
              textShadow: "0 6px 20px rgba(0,0,0,0.95)",
            }}
          >
            {s.sub}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Chrome: React.FC = () => {
  const frame = useCurrentFrame();
  const progress = (frame / TOTAL) * 100;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: 148,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "space-between",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 20,
          fontWeight: 800,
          letterSpacing: 4,
          color: `${CREAM}D8`,
          textShadow: "0 4px 16px rgba(0,0,0,0.9)",
        }}
      >
        <span>DEAR GOD • R25-01</span>
        <span style={{ color: GOLD }}>#7xGank</span>
      </div>
      <div
        style={{
          position: "absolute",
          top: 188,
          left: 68,
          right: 68,
          height: 2,
          backgroundColor: "rgba(255,255,255,0.16)",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progress}%`,
            background: `linear-gradient(90deg, ${CRIMSON}, ${AMBER}, ${GOLD})`,
          }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 220,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "space-between",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 18,
          fontWeight: 700,
          letterSpacing: 3,
          color: `${CREAM}99`,
          textShadow: "0 4px 14px rgba(0,0,0,0.9)",
        }}
      >
        <span>PO RACHMAN 7X</span>
        <span>SKYLANDER R25 TRONTON</span>
      </div>
    </AbsoluteFill>
  );
};

export const DearGodLyricFilm: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#030504" }}>
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.35} /></Sequence>
      <Sequence from={12}><Audio src={staticFile("sfx/impact.wav")} volume={0.62} /></Sequence>
      {SHOTS.slice(1).map((s) => (
        <React.Fragment key={s.label}>
          <Sequence from={s.from - 6}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.42} /></Sequence>
          <Sequence from={s.from + 2}><Audio src={staticFile("sfx/impact.wav")} volume={0.45} /></Sequence>
        </React.Fragment>
      ))}

      {SHOTS.map((s, i) => (
        <Sequence key={s.label} from={s.from} durationInFrames={s.dur + 24}>
          <ShotView s={s} index={i} />
        </Sequence>
      ))}

      <RainLayer />
      <Chrome />
    </AbsoluteFill>
  );
};
