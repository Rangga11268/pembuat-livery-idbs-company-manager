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
}> = ({ src, startScale = 1.02, endScale = 1.12, panY = -16, duration }) => {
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
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(4,8,6,0.72) 0%, rgba(4,8,6,0.10) 28%, rgba(4,8,6,0.12) 64%, rgba(4,8,6,0.88) 100%)",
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

const ShotHero: React.FC<{
  src: string;
  eyebrow: string;
  title: string;
  subtitle: string;
  duration: number;
  isOutro?: boolean;
  pill?: string;
}> = ({ src, eyebrow, title, subtitle, duration, isOutro = false, pill }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });
  const fadeOut = isOutro
    ? 1
    : interpolate(frame, [duration - 10, duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <PhotoKenBurns src={src} startScale={1.02} endScale={1.13} panY={-18} duration={duration} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270, paddingLeft: 64, paddingRight: 64 }}>
        <div
          style={{
            padding: "7px 22px",
            borderRadius: 999,
            backgroundColor: "rgba(204,24,38,0.92)",
            border: `1.5px solid ${GOLD}`,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 19,
            fontWeight: 800,
            letterSpacing: 4,
            color: CREAM,
            marginBottom: 14,
            opacity: s,
          }}
        >
          {eyebrow}
        </div>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontSize: 64,
            fontWeight: 700,
            color: GOLD,
            textAlign: "center",
            lineHeight: 1.08,
            textShadow: "0 10px 36px rgba(0,0,0,0.95)",
            transform: `translateY(${interpolate(s, [0, 1], [32, 0])}px)`,
            opacity: s,
          }}
        >
          {title}
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: "DejaVu Sans, Arial, sans-serif",
            fontSize: 23,
            fontWeight: 700,
            letterSpacing: 3,
            color: CREAM,
            textAlign: "center",
            opacity: s,
            textShadow: "0 6px 20px rgba(0,0,0,0.95)",
          }}
        >
          {subtitle}
        </div>
        {pill && (
          <div
            style={{
              marginTop: 26,
              padding: "13px 34px",
              borderRadius: 999,
              backgroundColor: CRIMSON,
              border: `2px solid ${AMBER}`,
              fontFamily: "DejaVu Sans, Arial, sans-serif",
              fontSize: 24,
              fontWeight: 800,
              letterSpacing: 3,
              color: CREAM,
              opacity: s,
            }}
          >
            {pill}
          </div>
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ShotStarsLyric: React.FC<{ duration: number }> = ({ duration }) => {
  const frame = useCurrentFrame();
  const l1 = interpolate(frame, [8, 28], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const l2 = interpolate(frame, [26, 46], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [duration - 10, duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <PhotoKenBurns src="assets/gemini_refs/12_d7514sp_rear_stars.jpg" startScale={1.03} endScale={1.13} duration={duration} />
      <OverlayHeader />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 270, paddingLeft: 64, paddingRight: 64 }}>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontStyle: "italic",
            fontSize: 48,
            color: CREAM,
            textAlign: "center",
            opacity: l1,
            textShadow: "0 8px 30px rgba(0,0,0,0.95)",
          }}
        >
          "Meet you in the stars
        </div>
        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontStyle: "italic",
            fontSize: 48,
            color: GOLD,
            textAlign: "center",
            marginTop: 4,
            opacity: l2,
            textShadow: "0 8px 30px rgba(0,0,0,0.95)",
          }}
        >
          tonight."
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
          — D 7514 SP • A7X
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const LineupMalam7xGank: React.FC = () => {
  return (
    <AbsoluteFill>
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.45} /></Sequence>
      <Sequence from={10}><Audio src={staticFile("sfx/impact.wav")} volume={0.68} /></Sequence>
      <Sequence from={102}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={204}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={306}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={408}><Audio src={staticFile("sfx/impact.wav")} volume={0.6} /></Sequence>
      <Sequence from={522}><Audio src={staticFile("sfx/impact.wav")} volume={0.65} /></Sequence>

      {/* 21s @ 30fps = 630 frames */}
      <Sequence from={0} durationInFrames={102}>
        <ShotHero
          src="assets/gemini_refs/11_exist_sdd_green.jpg"
          eyebrow="JETBUS 5 SDD"
          title="EXIST"
          subtitle="BANDUNG – TANGERANG  •  ANGKATAN MALAM"
          duration={102}
        />
      </Sequence>
      <Sequence from={102} durationInFrames={102}>
        <ShotHero
          src="assets/gemini_refs/15_danger_line_r25.jpg"
          eyebrow="SKYLANDER R25 TRONTON"
          title="DANGER LINE"
          subtitle="NEON UNDERGLOW  •  #7xGank"
          duration={102}
        />
      </Sequence>
      <Sequence from={204} durationInFrames={102}>
        <ShotHero
          src="assets/gemini_refs/09_blinded_in_chains.jpg"
          eyebrow="SCANIA TRONTON × JB5"
          title="BLINDED IN CHAINS"
          subtitle="BANDUNG – PURBALINGGA"
          duration={102}
        />
      </Sequence>
      <Sequence from={306} durationInFrames={102}>
        <ShotHero
          src="assets/gemini_refs/10_jb5_lineup_acid_rain.jpg"
          eyebrow="LINEUP GARASI BANDUNG"
          title="ACID RAIN"
          subtitle="MAD HATTER • COMING HOME • DANCING DEAD"
          duration={102}
        />
      </Sequence>
      <Sequence from={408} durationInFrames={114}>
        <ShotStarsLyric duration={114} />
      </Sequence>
      <Sequence from={522} durationInFrames={108}>
        <ShotHero
          src="assets/gemini_refs/14_jb3_jb5_nganjuk_lineup.jpg"
          eyebrow="3 KAROSERI • 1 BENDERA"
          title="RACHMAN 7X"
          subtitle="JB3+  •  JB5  •  SKYLANDER R25"
          duration={108}
          isOutro
          pill="TIM JB5 ATAU R25?"
        />
      </Sequence>
    </AbsoluteFill>
  );
};
