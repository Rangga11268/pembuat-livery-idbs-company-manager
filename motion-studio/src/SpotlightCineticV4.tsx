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

interface ShotCfg {
  src: string;
  tag: string;
  title: string;
  meta: string;
  from: number;
  dur: number;
  dir: 1 | -1;
}

const SHOTS: ShotCfg[] = [
  {
    src: "assets/gemini_refs/02_requiem_clean.jpg",
    tag: "01 / OPENER",
    title: "REQUIEM",
    meta: "GARASI BANDUNG • 21.00 WIB",
    from: 0,
    dur: 150,
    dir: 1,
  },
  {
    src: "assets/gemini_refs/13_heretic_6bay_lineup.jpg",
    tag: "02 / 6-BAY SHELTER",
    title: "HERETIC",
    meta: "D 7549 VO • THIS MEANS WAR",
    from: 150,
    dur: 162,
    dir: -1,
  },
  {
    src: "assets/gemini_refs/08_trashed_and_scattered.jpg",
    tag: "03 / R25 TRONTON",
    title: "TRASHED & SCATTERED",
    meta: "BANDUNG – PRINGSEWU",
    from: 312,
    dur: 168,
    dir: 1,
  },
  {
    src: "assets/gemini_refs/16_second_heartbeat_lineup.jpg",
    tag: "04 / HANGAR LINEUP",
    title: "SECOND HEARTBEAT",
    meta: "WICKED END • JB3+ NGANJUK",
    from: 480,
    dur: 168,
    dir: -1,
  },
  {
    src: "assets/gemini_refs/03_critical_acclaim_rear.jpg",
    tag: "05 / REAR QUOTE",
    title: "CRITICAL ACCLAIM",
    meta: '"Shh, quiet, you might piss somebody off."',
    from: 648,
    dur: 162,
    dir: 1,
  },
  {
    src: "assets/gemini_refs/06_garasi_bandung_drone.jpg",
    tag: "06 / FINALE",
    title: "RACHMAN 7X",
    meta: "3 KAROSERI • 1 BENDERA • #7xGank",
    from: 810,
    dur: 150,
    dir: -1,
  },
];

const TOTAL = 960; // 16s @ 60fps

const CineticShot: React.FC<{ s: ShotCfg; index: number }> = ({ s, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Diagonal shutter wipe reveal (Cinetic signature transition)
  const wipe = interpolate(frame, [0, 18], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const clipPath =
    index === 0
      ? "none"
      : s.dir === 1
      ? `polygon(0% 0%, ${wipe + 18}% 0%, ${wipe - 8}% 100%, 0% 100%)`
      : `polygon(${100 - wipe - 18}% 0%, 100% 0%, 100% 100%, ${100 - wipe + 8}% 100%)`;

  // Micro impact punch + smooth continuous push-in (no dead static frames)
  const punch = spring({ frame, fps, config: { damping: 14, stiffness: 220 } });
  const push = interpolate(frame, [0, s.dur], [1.03, 1.13], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = push + (1 - punch) * 0.05;
  const tx = interpolate(frame, [0, s.dur], [s.dir * -12, s.dir * 12]);

  // Fast crisp typography lock-in (staggered)
  const tIn = spring({ frame: frame - 8, fps, config: { damping: 16, stiffness: 210 } });
  const mIn = spring({ frame: frame - 16, fps, config: { damping: 16, stiffness: 180 } });

  return (
    <AbsoluteFill style={{ clipPath, overflow: "hidden", backgroundColor: "#030504" }}>
      <Img
        src={staticFile(s.src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale}) translateX(${tx}px)`,
        }}
      />
      {/* Clean cinema vignette */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(3,6,5,0.72) 0%, rgba(3,6,5,0.08) 26%, rgba(3,6,5,0.08) 60%, rgba(3,6,5,0.92) 100%)",
        }}
      />
      {/* Subtle flash frame on cut */}
      {index > 0 && frame < 5 && (
        <AbsoluteFill
          style={{
            backgroundColor: GOLD,
            opacity: interpolate(frame, [0, 5], [0.22, 0]),
          }}
        />
      )}
      {/* Bottom editorial lock-up inside TikTok safe zone */}
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "flex-start",
          padding: "0 68px 290px 68px",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            marginBottom: 14,
            opacity: tIn,
            transform: `translateX(${interpolate(tIn, [0, 1], [-28, 0])}px)`,
          }}
        >
          <div style={{ width: 32, height: 4, backgroundColor: CRIMSON }} />
          <span
            style={{
              fontFamily: "DejaVu Sans, Arial, sans-serif",
              fontSize: 20,
              fontWeight: 800,
              letterSpacing: 4,
              color: AMBER,
            }}
          >
            {s.tag}
          </span>
        </div>

        <div
          style={{
            fontFamily: "DejaVu Serif, Georgia, serif",
            fontSize: s.title.length > 15 ? 56 : 70,
            fontWeight: 700,
            color: CREAM,
            lineHeight: 1.04,
            letterSpacing: 1,
            textShadow: "0 10px 36px rgba(0,0,0,0.95)",
            opacity: tIn,
            transform: `translateY(${interpolate(tIn, [0, 1], [28, 0])}px)`,
          }}
        >
          {s.title}
        </div>

        <div
          style={{
            marginTop: 12,
            fontFamily: s.meta.startsWith('"') ? "DejaVu Serif, Georgia, serif" : "DejaVu Sans, Arial, sans-serif",
            fontStyle: s.meta.startsWith('"') ? "italic" : "normal",
            fontSize: s.meta.startsWith('"') ? 28 : 23,
            fontWeight: s.meta.startsWith('"') ? 400 : 700,
            letterSpacing: s.meta.startsWith('"') ? 0.5 : 3,
            color: GOLD,
            opacity: mIn,
            transform: `translateY(${interpolate(mIn, [0, 1], [18, 0])}px)`,
            textShadow: "0 6px 22px rgba(0,0,0,0.95)",
          }}
        >
          {s.meta}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Persistent match-cut chrome (stays locked across all 6 cuts!)
const PersistentChrome: React.FC = () => {
  const frame = useCurrentFrame();
  const progress = (frame / TOTAL) * 100;
  const idx = Math.min(
    SHOTS.length,
    SHOTS.findIndex((s) => frame >= s.from && frame < s.from + s.dur) + 1 || SHOTS.length
  );

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {/* Top persistent brand line */}
      <div
        style={{
          position: "absolute",
          top: 148,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 20,
          fontWeight: 800,
          letterSpacing: 4,
          color: `${CREAM}D8`,
          textShadow: "0 4px 18px rgba(0,0,0,0.9)",
        }}
      >
        <span>PO RACHMAN 7X</span>
        <span style={{ color: GOLD }}>0{idx} / 0{SHOTS.length}</span>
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

      {/* Bottom persistent signature */}
      <div
        style={{
          position: "absolute",
          bottom: 220,
          left: 68,
          right: 68,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 19,
          fontWeight: 700,
          letterSpacing: 3,
          color: `${CREAM}99`,
          textShadow: "0 4px 14px rgba(0,0,0,0.9)",
        }}
      >
        <span>GARASI BANDUNG</span>
        <span style={{ color: GOLD }}>#7xGank</span>
      </div>
    </AbsoluteFill>
  );
};

export const SpotlightCineticV4: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#030504" }}>
      {/* Beat-tight SFX hits on every diagonal shutter cut */}
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.42} /></Sequence>
      <Sequence from={8}><Audio src={staticFile("sfx/impact.wav")} volume={0.7} /></Sequence>
      {SHOTS.slice(1).map((s) => (
        <React.Fragment key={s.tag}>
          <Sequence from={s.from - 6}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.52} /></Sequence>
          <Sequence from={s.from + 2}><Audio src={staticFile("sfx/impact.wav")} volume={0.58} /></Sequence>
        </React.Fragment>
      ))}

      {/* Overlapping diagonal wipe stack */}
      {SHOTS.map((s, i) => (
        <Sequence key={s.tag} from={s.from} durationInFrames={s.dur + 20}>
          <CineticShot s={s} index={i} />
        </Sequence>
      ))}

      {/* Always-locked chrome on top */}
      <PersistentChrome />
    </AbsoluteFill>
  );
};
