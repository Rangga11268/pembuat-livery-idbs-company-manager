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

const PhotoKenBurns: React.FC<{
  src: string;
  startScale?: number;
  endScale?: number;
  panY?: number;
  duration: number;
}> = ({ src, startScale = 1.02, endScale = 1.12, panY = 0, duration }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, duration], [startScale, endScale], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.quad),
  });
  const y = interpolate(frame, [0, duration], [0, panY], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#040605" }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translateY(${y}px)`,
        }}
      />
      {/* Moody cinematic top/bottom vignette for razor-sharp typography */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(4,8,6,0.72) 0%, rgba(4,8,6,0.12) 28%, rgba(4,8,6,0.12) 64%, rgba(4,8,6,0.88) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

const OverlayHeader: React.FC = () => (
  <div
    style={{
      position: "absolute",
      top: 150,
      left: 64,
      right: 64,
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      fontFamily: "DejaVu Sans, Arial, sans-serif",
      fontSize: 21,
      fontWeight: 800,
      letterSpacing: 4,
      color: `${CREAM}CC`,
      textShadow: "0 4px 16px rgba(0,0,0,0.85)",
    }}
  >
    <span>PO RACHMAN 7X</span>
    <span style={{ color: GOLD }}>#7xGank</span>
  </div>
);

const ShotOpener: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: frame - 8, fps, config: { damping: 14, stiffness: 150 } });
  const fadeOut = interpolate(frame, [96, 108], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <PhotoKenBurns src="assets/gemini_refs/02_requiem_clean.jpg" startScale={1.04} endScale={1.15} duration={108} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 280 }}>
        <div
          style={{
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: 7,
            color: AMBER,
            marginBottom: 12,
            opacity: s,
          }}
        >
          GARASI BANDUNG • MALAM
        </div>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontSize: 78,
            fontWeight: 700,
            color: CREAM,
            textAlign: "center",
            lineHeight: 1.05,
            textShadow: "0 12px 40px rgba(0,0,0,0.9)",
            transform: `translateY(${interpolate(s, [0, 1], [36, 0])}px)`,
            opacity: s,
          }}
        >
          CEK KANDANG
          <br />
          <span style={{ color: GOLD }}>#7xGank</span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ShotUnit: React.FC<{
  src: string;
  tag: string;
  title: string;
  route: string;
  duration: number;
}> = ({ src, tag, title, route, duration }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 15, stiffness: 140 } });
  const fadeOut = interpolate(frame, [duration - 10, duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <PhotoKenBurns src={src} startScale={1.02} endScale={1.12} panY={-18} duration={duration} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270, paddingLeft: 64, paddingRight: 64 }}>
        <div
          style={{
            padding: "8px 24px",
            borderRadius: 999,
            backgroundColor: CRIMSON,
            border: `1.5px solid ${GOLD}`,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 20,
            fontWeight: 800,
            letterSpacing: 4,
            color: CREAM,
            marginBottom: 16,
            opacity: s,
          }}
        >
          {tag}
        </div>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontSize: 66,
            fontWeight: 700,
            color: GOLD,
            textAlign: "center",
            textShadow: "0 10px 34px rgba(0,0,0,0.95)",
            transform: `translateY(${interpolate(s, [0, 1], [30, 0])}px)`,
            opacity: s,
          }}
        >
          {title}
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 24,
            fontWeight: 700,
            letterSpacing: 3,
            color: CREAM,
            opacity: s,
            textShadow: "0 6px 20px rgba(0,0,0,0.95)",
          }}
        >
          {route}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ShotLyricQuote: React.FC = () => {
  const frame = useCurrentFrame();
  const l1 = interpolate(frame, [8, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l2 = interpolate(frame, [24, 42], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [104, 114], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <PhotoKenBurns src="assets/gemini_refs/03_critical_acclaim_rear.jpg" startScale={1.03} endScale={1.13} duration={114} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270, paddingLeft: 64, paddingRight: 64 }}>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontStyle: "italic",
            fontSize: 44,
            color: CREAM,
            textAlign: "center",
            lineHeight: 1.25,
            opacity: l1,
            textShadow: "0 8px 30px rgba(0,0,0,0.95)",
          }}
        >
          "Shh, quiet,
        </div>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontStyle: "italic",
            fontSize: 44,
            color: GOLD,
            textAlign: "center",
            lineHeight: 1.25,
            marginTop: 6,
            opacity: l2,
            textShadow: "0 8px 30px rgba(0,0,0,0.95)",
          }}
        >
          you might piss somebody off."
        </div>
        <div
          style={{
            marginTop: 18,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 22,
            fontWeight: 800,
            letterSpacing: 5,
            color: AMBER,
            opacity: l2,
          }}
        >
          — CRITICAL ACCLAIM • A7X
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ShotDroneOutro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });

  return (
    <AbsoluteFill>
      <PhotoKenBurns src="assets/gemini_refs/06_garasi_bandung_drone.jpg" startScale={1.02} endScale={1.14} duration={114} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270, paddingLeft: 64, paddingRight: 64 }}>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontSize: 64,
            fontWeight: 700,
            color: GOLD,
            textAlign: "center",
            textShadow: "0 12px 40px rgba(0,0,0,0.95)",
            opacity: s,
          }}
        >
          RACHMAN 7X
        </div>
        <div
          style={{
            marginTop: 8,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 23,
            fontWeight: 700,
            letterSpacing: 5,
            color: CREAM,
            opacity: s,
          }}
        >
          GARASI BANDUNG • #7xGank
        </div>
        <div
          style={{
            marginTop: 28,
            padding: "14px 36px",
            borderRadius: 999,
            backgroundColor: CRIMSON,
            border: `2px solid ${GOLD}`,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: 3,
            color: CREAM,
            opacity: s,
          }}
        >
          TIM HIJAU ATAU BURGUNDY?
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const SpotlightA7X: React.FC = () => {
  return (
    <AbsoluteFill>
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.45} /></Sequence>
      <Sequence from={10}><Audio src={staticFile("sfx/impact.wav")} volume={0.68} /></Sequence>
      <Sequence from={108}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={210}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={312}><Audio src={staticFile("sfx/impact.wav")} volume={0.6} /></Sequence>
      <Sequence from={426}><Audio src={staticFile("sfx/impact.wav")} volume={0.62} /></Sequence>

      {/* 18s @ 30fps = 540 frames */}
      <Sequence from={0} durationInFrames={108}><ShotOpener /></Sequence>
      <Sequence from={108} durationInFrames={102}>
        <ShotUnit
          src="assets/gemini_refs/04_dear_god_hero.jpg"
          tag="SKYLANDER R25 TRONTON"
          title="DEAR GOD"
          route="BANDUNG – DEMAK  •  R25-01"
          duration={102}
        />
      </Sequence>
      <Sequence from={210} durationInFrames={102}>
        <ShotUnit
          src="assets/gemini_refs/05_shepherd_of_fire.jpg"
          tag="SCANIA TRONTON"
          title="SHEPHERD OF FIRE"
          route="BANDUNG – TULUNGAGUNG"
          duration={102}
        />
      </Sequence>
      <Sequence from={312} durationInFrames={114}><ShotLyricQuote /></Sequence>
      <Sequence from={426} durationInFrames={114}><ShotDroneOutro /></Sequence>
    </AbsoluteFill>
  );
};
