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

const GREEN_BG = "#04160E";
const GREEN_MID = "#08301E";
const GOLD = "#E6CA7A";
const GOLD_SOFT = "#C9A44A";
const CRIMSON = "#CC1826";
const AMBER = "#F4B424";
const CREAM = "#F4F2EC";

const Backdrop: React.FC<{ pulse?: number }> = ({ pulse = 0 }) => {
  const frame = useCurrentFrame();
  const drift = interpolate(frame, [0, 540], [-40, 40]);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${50 + pulse * 8}% ${38 - pulse * 4}%, ${GREEN_MID} 0%, ${GREEN_BG} 58%, #020805 100%)`,
        overflow: "hidden",
      }}
    >
      {/* Subtle architectural diagonal slash accents echoing the livery */}
      <div
        style={{
          position: "absolute",
          top: -160,
          right: -120 + drift * 0.4,
          width: 34,
          height: 2300,
          backgroundColor: CRIMSON,
          opacity: 0.22,
          transform: "rotate(18deg)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: -160,
          right: -72 + drift * 0.4,
          width: 10,
          height: 2300,
          backgroundColor: AMBER,
          opacity: 0.34,
          transform: "rotate(18deg)",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: -200,
          left: -120 - drift * 0.3,
          width: 22,
          height: 1600,
          backgroundColor: GOLD_SOFT,
          opacity: 0.14,
          transform: "rotate(18deg)",
        }}
      />
      {/* Top & bottom thin gold editorial hairlines */}
      <div
        style={{
          position: "absolute",
          top: 210,
          left: 64,
          right: 64,
          height: 1,
          background: `linear-gradient(90deg, transparent, ${GOLD}55, transparent)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 240,
          left: 64,
          right: 64,
          height: 1,
          background: `linear-gradient(90deg, transparent, ${GOLD}55, transparent)`,
        }}
      />
      {/* Subtle top eyebrow badge */}
      <div
        style={{
          position: "absolute",
          top: 158,
          left: 64,
          right: 64,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 22,
          letterSpacing: 4,
          color: `${CREAM}B8`,
          fontWeight: 700,
        }}
      >
        <span>PO RACHMAN 7X</span>
        <span style={{ color: GOLD }}>#7xGank</span>
      </div>
    </AbsoluteFill>
  );
};

const SceneHook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const slam = spring({ frame: frame - 12, fps, config: { damping: 12, stiffness: 180 } });
  const subIn = spring({ frame: frame - 26, fps, config: { damping: 16, stiffness: 140 } });
  const slashX = interpolate(frame, [6, 30], [-1100, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const fadeOut = interpolate(frame, [72, 84], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center" }}>
      {/* Diagonal hero slash (cleanly behind text, never cutting eyebrow) */}
      <div
        style={{
          position: "absolute",
          width: 1500,
          height: 14,
          background: `linear-gradient(90deg, ${CRIMSON}, ${AMBER})`,
          transform: `translateX(${slashX}px) rotate(-10deg)`,
          top: 960,
          opacity: 0.26,
          zIndex: 0,
        }}
      />
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 26,
          letterSpacing: 8,
          color: AMBER,
          fontWeight: 700,
          marginBottom: 22,
          zIndex: 1,
          opacity: interpolate(frame, [4, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        }}
      >
        NEW SLEEPER RELEASE
      </div>
      <div
        style={{
          fontFamily: "DejaVu Serif, Georgia, serif",
          fontSize: 164,
          fontWeight: 700,
          color: GOLD,
          lineHeight: 0.95,
          letterSpacing: 4,
          transform: `scale(${interpolate(slam, [0, 1], [1.45, 1])})`,
          opacity: interpolate(frame, [10, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
          textShadow: "0 18px 60px rgba(0,0,0,0.65)",
        }}
      >
        4:00 AM
      </div>
      <div
        style={{
          marginTop: 34,
          padding: "12px 32px",
          borderRadius: 999,
          backgroundColor: CRIMSON,
          border: `2px solid ${AMBER}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 26,
          fontWeight: 800,
          letterSpacing: 5,
          color: CREAM,
          transform: `translateY(${interpolate(subIn, [0, 1], [32, 0])}px)`,
          opacity: subIn,
        }}
      >
        SDD-SPL-01  •  SLEEPER EDITION
      </div>
      <div
        style={{
          marginTop: 28,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 24,
          letterSpacing: 5,
          color: `${CREAM}C8`,
          opacity: subIn,
        }}
      >
        JETBUS 5 SUPER DOUBLE DECKER
      </div>
    </AbsoluteFill>
  );
};

const SceneFrontReveal: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const floatY = Math.sin(frame / 14) * 6;
  const fadeOut = interpolate(frame, [72, 84], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 64px" }}>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 24,
          letterSpacing: 7,
          color: GOLD,
          fontWeight: 700,
          marginBottom: 24,
          opacity: pop,
        }}
      >
        01 / TAMPAK DEPAN
      </div>
      <div
        style={{
          padding: 28,
          borderRadius: 28,
          background: "linear-gradient(180deg, rgba(255,255,255,0.06) 0%, rgba(0,0,0,0.45) 100%)",
          border: `1.5px solid ${GOLD}55`,
          boxShadow: "0 30px 90px rgba(0,0,0,0.7)",
          transform: `translateY(${interpolate(pop, [0, 1], [60, 0]) + floatY}px) scale(${interpolate(pop, [0, 1], [0.88, 1])})`,
        }}
      >
        <Img
          src={staticFile("assets/sdd_front.png")}
          style={{ width: 620, height: "auto", display: "block", borderRadius: 16 }}
        />
      </div>
      <div
        style={{
          marginTop: 32,
          textAlign: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          opacity: pop,
        }}
      >
        <div style={{ fontSize: 40, fontWeight: 800, color: CREAM, letterSpacing: 2 }}>
          BRITISH RACING GREEN
        </div>
        <div style={{ fontSize: 24, color: GOLD, letterSpacing: 3, marginTop: 8 }}>
          KACA DEPAN BERSIH  •  4:00 AM
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SceneSidePan: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const panX = interpolate(frame, [0, 120], [180, -1080], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const fadeOut = interpolate(frame, [114, 126], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 24,
          letterSpacing: 7,
          color: GOLD,
          fontWeight: 700,
          marginBottom: 24,
          opacity: enter,
        }}
      >
        02 / SILUET SAMPING FULL
      </div>
      {/* Wide cinema frame panning across the full HD side render */}
      <div
        style={{
          width: 980,
          height: 620,
          overflow: "hidden",
          borderRadius: 24,
          border: `1.5px solid ${GOLD}66`,
          backgroundColor: "#020604",
          boxShadow: "0 30px 90px rgba(0,0,0,0.75)",
          position: "relative",
        }}
      >
        <Img
          src={staticFile("assets/sdd_side_full.png")}
          style={{
            height: 620,
            width: "auto",
            position: "absolute",
            left: 0,
            top: 0,
            transform: `translateX(${panX}px)`,
          }}
        />
        {/* Subtle crimson progress bar at bottom of cinema frame */}
        <div
          style={{
            position: "absolute",
            bottom: 0,
            left: 0,
            height: 6,
            width: `${interpolate(frame, [0, 120], [8, 100], { extrapolateRight: "clamp" })}%`,
            background: `linear-gradient(90deg, ${CRIMSON}, ${AMBER})`,
          }}
        />
      </div>
      <div
        style={{
          marginTop: 32,
          textAlign: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
        }}
      >
        <div style={{ fontSize: 38, fontWeight: 800, color: CREAM, letterSpacing: 2 }}>
          MONOGRAM 7X  ×  AMBER SLASH
        </div>
        <div style={{ fontSize: 23, color: AMBER, letterSpacing: 3, marginTop: 8 }}>
          MENYATU DI ATAS KISI-KISI 3D ASLI
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SceneDetailCards: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const c1 = spring({ frame, fps, config: { damping: 14, stiffness: 150 } });
  const c2 = spring({ frame: frame - 18, fps, config: { damping: 14, stiffness: 150 } });
  const fadeOut = interpolate(frame, [90, 102], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const cardStyle = (p: number, offset: number): React.CSSProperties => ({
    width: 920,
    padding: 20,
    borderRadius: 24,
    backgroundColor: "rgba(4, 22, 14, 0.88)",
    border: `1.5px solid ${GOLD}66`,
    boxShadow: "0 24px 60px rgba(0,0,0,0.65)",
    transform: `translateX(${interpolate(p, [0, 1], [offset, 0])}px)`,
    opacity: p,
  });

  return (
    <AbsoluteFill
      style={{
        opacity: fadeOut,
        justifyContent: "center",
        alignItems: "center",
        gap: 34,
        padding: "0 64px",
      }}
    >
      <div style={{ fontFamily: "DejaVu Sans, Arial, sans-serif", fontSize: 24, letterSpacing: 7, color: GOLD, fontWeight: 700 }}>
        03 / DETAIL PRESISI
      </div>
      <div style={cardStyle(c1, -180)}>
        <Img src={staticFile("assets/sdd_7x_closeup.png")} style={{ width: "100%", borderRadius: 14, display: "block" }} />
        <div style={{ marginTop: 14, display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: "DejaVu Sans, Arial, sans-serif" }}>
          <span style={{ color: CREAM, fontSize: 26, fontWeight: 800 }}>7X CRIMSON MONOGRAM</span>
          <span style={{ color: AMBER, fontSize: 20, fontWeight: 700, letterSpacing: 2 }}>HD LOUVER</span>
        </div>
      </div>
      <div style={cardStyle(c2, 180)}>
        <Img src={staticFile("assets/sdd_sleeper_badge.png")} style={{ width: "100%", borderRadius: 14, display: "block" }} />
        <div style={{ marginTop: 14, display: "flex", justifyContent: "space-between", alignItems: "center", fontFamily: "DejaVu Sans, Arial, sans-serif" }}>
          <span style={{ color: CREAM, fontSize: 26, fontWeight: 800 }}>KACA SLEEPER GOLD</span>
          <span style={{ color: GOLD, fontSize: 20, fontWeight: 700, letterSpacing: 2 }}>CLEAN GLASS</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SceneRearLyric: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const l1 = interpolate(frame, [10, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l2 = interpolate(frame, [24, 42], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [66, 78], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 72px" }}>
      <div
        style={{
          padding: 22,
          borderRadius: 26,
          border: `1.5px solid ${GOLD}55`,
          backgroundColor: "rgba(0,0,0,0.45)",
          boxShadow: "0 24px 70px rgba(0,0,0,0.7)",
          transform: `scale(${interpolate(enter, [0, 1], [0.9, 1])})`,
          marginBottom: 42,
        }}
      >
        <Img src={staticFile("assets/sdd_rear.png")} style={{ width: 470, borderRadius: 16, display: "block" }} />
      </div>
      <div style={{ textAlign: "center", fontFamily: "DejaVu Serif, Georgia, serif", fontStyle: "italic" }}>
        <div style={{ fontSize: 42, color: CREAM, opacity: l1, lineHeight: 1.25 }}>
          "Come back to me,
        </div>
        <div style={{ fontSize: 42, color: GOLD, opacity: l2, lineHeight: 1.25, marginTop: 6 }}>
          before the dawn at 4:00 AM."
        </div>
        <div
          style={{
            marginTop: 20,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontStyle: "normal",
            fontSize: 22,
            letterSpacing: 6,
            color: AMBER,
            fontWeight: 700,
            opacity: l2,
          }}
        >
          — AVENGED SEVENFOLD
        </div>
      </div>
    </AbsoluteFill>
  );
};

const SceneOutro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 72px" }}>
      <div
        style={{
          width: 440,
          height: 440,
          borderRadius: 28,
          overflow: "hidden",
          border: `2px solid ${GOLD}`,
          boxShadow: "0 28px 80px rgba(0,0,0,0.75)",
          transform: `scale(${interpolate(enter, [0, 1], [0.85, 1])})`,
          marginBottom: 40,
        }}
      >
        <Img src={staticFile("assets/sdd_sheet.png")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      <div
        style={{
          fontFamily: "DejaVu Serif, Georgia, serif",
          fontSize: 72,
          fontWeight: 700,
          color: GOLD,
          letterSpacing: 2,
          opacity: enter,
        }}
      >
        RACHMAN 7X
      </div>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 24,
          letterSpacing: 7,
          color: CREAM,
          marginTop: 8,
          opacity: enter,
        }}
      >
        TRANSPORTATION  •  #7xGank
      </div>
      <div
        style={{
          marginTop: 42,
          padding: "16px 40px",
          borderRadius: 999,
          backgroundColor: CRIMSON,
          border: `2px solid ${AMBER}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 26,
          fontWeight: 800,
          letterSpacing: 3,
          color: CREAM,
          transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px)`,
          opacity: enter,
        }}
      >
        CUSTOM LIVERY? DM TIKTOK
      </div>
      <div
        style={{
          marginTop: 22,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 22,
          color: `${CREAM}B8`,
          letterSpacing: 2,
          opacity: enter,
        }}
      >
        JB5 SHD  •  SDD  •  R25  •  2048px HD SOLID
      </div>
    </AbsoluteFill>
  );
};

export const SleeperLaunch: React.FC = () => {
  const frame = useCurrentFrame();
  const pulse = Math.sin((frame / 540) * Math.PI * 2);

  return (
    <AbsoluteFill>
      <Backdrop pulse={pulse} />

      {/* SFX Timeline */}
      <Sequence from={0}>
        <Audio src={staticFile("sfx/riser.wav")} volume={0.45} />
      </Sequence>
      <Sequence from={12}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={84}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={168}>
        <Audio src={staticFile("sfx/whoosh.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={294}>
        <Audio src={staticFile("sfx/pop.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={312}>
        <Audio src={staticFile("sfx/pop.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={396}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.55} />
      </Sequence>
      <Sequence from={474}>
        <Audio src={staticFile("sfx/impact.wav")} volume={0.65} />
      </Sequence>

      {/* 6 Kinetic Scenes (18s @ 30fps) */}
      <Sequence from={0} durationInFrames={84}>
        <SceneHook />
      </Sequence>
      <Sequence from={84} durationInFrames={84}>
        <SceneFrontReveal />
      </Sequence>
      <Sequence from={168} durationInFrames={126}>
        <SceneSidePan />
      </Sequence>
      <Sequence from={294} durationInFrames={102}>
        <SceneDetailCards />
      </Sequence>
      <Sequence from={396} durationInFrames={78}>
        <SceneRearLyric />
      </Sequence>
      <Sequence from={474} durationInFrames={66}>
        <SceneOutro />
      </Sequence>
    </AbsoluteFill>
  );
};
