import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const BG = "#07090C";
const SURFACE = "#11151C";
const GOLD = "#E6CA7A";
const CREAM = "#F4F2EC";
const MUTED = "#9AA4B0";

const UNITS = [
  { num: "01", img: "assets/ds_01.png", name: "OBSIDIAN GOLD", nick: "DEAR GOD", accent: "#E6C15A", code: "R25-01" },
  { num: "02", img: "assets/ds_02.png", name: "MIDNIGHT PLUM", nick: "SO FAR AWAY", accent: "#B884D8", code: "R25-02" },
  { num: "03", img: "assets/ds_03.png", name: "CHARCOAL EMBER", nick: "SHEPHERD OF FIRE", accent: "#E86A38", code: "R25-03" },
  { num: "04", img: "assets/ds_05.png", name: "ARCTIC SLATE", nick: "SAVE ME", accent: "#6CC6E8", code: "R25-05" },
  { num: "05", img: "assets/ds_09.png", name: "ESPRESSO BRONZE", nick: "REQUIEM", accent: "#C89566", code: "R25-09" },
];

const BattleBg: React.FC<{ accent?: string }> = ({ accent = GOLD }) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(circle at 50% 35%, ${accent}22 0%, ${BG} 56%, #030405 100%)`,
    }}
  >
    <div
      style={{
        position: "absolute",
        top: 152,
        left: 64,
        right: 64,
        display: "flex",
        justifyContent: "space-between",
        fontFamily: "DejaVu Sans, Arial, sans-serif",
        fontSize: 21,
        fontWeight: 800,
        letterSpacing: 4,
        color: `${CREAM}B8`,
      }}
    >
      <span>R25 DARK SPECIAL</span>
      <span style={{ color: GOLD }}>#7xGank</span>
    </div>
    <div
      style={{
        position: "absolute",
        bottom: 185,
        left: 64,
        right: 64,
        display: "flex",
        justifyContent: "space-between",
        fontFamily: "DejaVu Sans, Arial, sans-serif",
        fontSize: 19,
        fontWeight: 700,
        letterSpacing: 3,
        color: `${CREAM}70`,
      }}
    >
      <span>PO RACHMAN 7X</span>
      <span>SKYLANDER R25 TRONTON</span>
    </div>
  </AbsoluteFill>
);

const HookShot: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 12, stiffness: 180 } });
  const fadeOut = interpolate(frame, [62, 72], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 72px" }}>
      <BattleBg accent={GOLD} />
      <div style={{ fontFamily: "DejaVu Sans, Arial, sans-serif", fontSize: 24, fontWeight: 800, letterSpacing: 6, color: GOLD, marginBottom: 24 }}>
        ADU WARNA SPECIAL EDITION
      </div>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 96,
          fontWeight: 900,
          color: CREAM,
          textAlign: "center",
          lineHeight: 1.02,
          transform: `scale(${interpolate(s, [0, 1], [1.28, 1])})`,
          opacity: s,
        }}
      >
        PILIH
        <br />
        <span style={{ color: GOLD }}>MANA?</span>
      </div>
      <div
        style={{
          marginTop: 34,
          padding: "14px 36px",
          borderRadius: 999,
          backgroundColor: "#CC1826",
          border: `2px solid ${GOLD}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 26,
          fontWeight: 800,
          letterSpacing: 4,
          color: CREAM,
        }}
      >
        5 VARIAN R25 DARK SPECIAL
      </div>
    </AbsoluteFill>
  );
};

const UnitShot: React.FC<{ u: (typeof UNITS)[number]; idx: number }> = ({ u }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 165 } });
  const fadeOut = interpolate(frame, [46, 54], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 56px" }}>
      <BattleBg accent={u.accent} />
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 120,
          fontWeight: 900,
          color: u.accent,
          letterSpacing: 4,
          lineHeight: 0.9,
          marginBottom: 14,
          transform: `scale(${interpolate(s, [0, 1], [1.3, 1])})`,
        }}
      >
        {u.num}
      </div>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 48,
          fontWeight: 900,
          color: CREAM,
          letterSpacing: 2,
          marginBottom: 28,
          opacity: s,
        }}
      >
        {u.name}
      </div>
      <div
        style={{
          width: 960,
          padding: 18,
          borderRadius: 24,
          backgroundColor: SURFACE,
          border: `2.5px solid ${u.accent}`,
          boxShadow: `0 26px 80px rgba(0,0,0,0.75), 0 0 40px ${u.accent}22`,
          transform: `translateY(${interpolate(s, [0, 1], [50, 0])}px) scale(${interpolate(s, [0, 1], [0.92, 1])})`,
        }}
      >
        <Img src={staticFile(u.img)} style={{ width: "100%", borderRadius: 14, display: "block" }} />
        <div
          style={{
            marginTop: 14,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            padding: "0 6px",
          }}
        >
          <span style={{ fontSize: 24, fontWeight: 800, color: CREAM, letterSpacing: 2 }}>{u.nick}</span>
          <span style={{ fontSize: 20, fontWeight: 800, color: u.accent, letterSpacing: 2 }}>{u.code}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const VoteShot: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pulse = 1 + Math.sin(frame / 6) * 0.03;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 56px", gap: 16 }}>
      <BattleBg accent={GOLD} />
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 40,
          fontWeight: 900,
          color: CREAM,
          letterSpacing: 2,
          marginBottom: 8,
        }}
      >
        FAVORITMU <span style={{ color: GOLD }}>NOMOR BERAPA?</span>
      </div>
      {UNITS.map((u, i) => {
        const p = spring({ frame: frame - i * 5, fps, config: { damping: 14, stiffness: 160 } });
        return (
          <div
            key={u.num}
            style={{
              width: 960,
              display: "flex",
              alignItems: "center",
              gap: 18,
              padding: "10px 18px",
              borderRadius: 18,
              backgroundColor: SURFACE,
              border: `1.5px solid ${u.accent}AA`,
              opacity: p,
              transform: `translateX(${interpolate(p, [0, 1], [-80, 0])}px)`,
            }}
          >
            <span style={{ fontFamily: "DejaVu Sans, Arial, sans-serif", fontSize: 34, fontWeight: 900, color: u.accent, width: 58 }}>
              {u.num}
            </span>
            <Img src={staticFile(u.img)} style={{ width: 320, height: 84, objectFit: "cover", borderRadius: 10 }} />
            <div style={{ fontFamily: "DejaVu Sans, Arial, sans-serif", flex: 1 }}>
              <div style={{ fontSize: 24, fontWeight: 900, color: CREAM }}>{u.name}</div>
              <div style={{ fontSize: 18, fontWeight: 700, color: MUTED, letterSpacing: 1.5 }}>{u.nick}</div>
            </div>
          </div>
        );
      })}
      <div
        style={{
          marginTop: 22,
          padding: "18px 46px",
          borderRadius: 999,
          backgroundColor: "#CC1826",
          border: `2.5px solid ${GOLD}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 30,
          fontWeight: 900,
          letterSpacing: 3,
          color: CREAM,
          transform: `scale(${pulse})`,
        }}
      >
        KOMEN 01 – 05 DI BAWAH!
      </div>
    </AbsoluteFill>
  );
};

export const R25DarkBattle: React.FC = () => {
  return (
    <AbsoluteFill>
      {/* SFX */}
      <Sequence from={0}><Audio src={staticFile("sfx/impact.wav")} volume={0.65} /></Sequence>
      {UNITS.map((u, i) => (
        <Sequence key={u.num} from={72 + i * 54}>
          <Audio src={staticFile("sfx/pop.wav")} volume={0.55} />
        </Sequence>
      ))}
      <Sequence from={342}><Audio src={staticFile("sfx/impact.wav")} volume={0.65} /></Sequence>

      {/* 15s @ 30fps = 450 frames */}
      <Sequence from={0} durationInFrames={72}><HookShot /></Sequence>
      {UNITS.map((u, i) => (
        <Sequence key={u.num} from={72 + i * 54} durationInFrames={54}>
          <UnitShot u={u} idx={i} />
        </Sequence>
      ))}
      <Sequence from={342} durationInFrames={108}><VoteShot /></Sequence>
    </AbsoluteFill>
  );
};
