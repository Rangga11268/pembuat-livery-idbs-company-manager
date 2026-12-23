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

const BG = "#070B09";
const SURFACE = "#101815";
const GOLD = "#E6CA7A";
const AMBER = "#F4B424";
const CRIMSON = "#CC1826";
const GREEN_ACCENT = "#167A4B";
const CREAM = "#F4F2EC";
const MUTED = "#A6B0AA";

const StepperBar: React.FC<{ step: 1 | 2 | 3 }> = ({ step }) => {
  const items = ["01 PORTOFOLIO", "02 HARGA", "03 ORDER"];
  return (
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
        gap: 12,
      }}
    >
      {items.map((label, i) => {
        const active = i + 1 <= step;
        return (
          <div
            key={label}
            style={{
              flex: 1,
              textAlign: "center",
              padding: "10px 8px",
              borderRadius: 999,
              fontSize: 18,
              fontWeight: 800,
              letterSpacing: 2,
              backgroundColor: active ? GREEN_ACCENT : "rgba(255,255,255,0.06)",
              border: `1.5px solid ${active ? GOLD : "rgba(255,255,255,0.12)"}`,
              color: active ? CREAM : MUTED,
            }}
          >
            {label}
          </div>
        );
      })}
    </div>
  );
};

const EditorialBg: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = interpolate(frame, [0, 720], [-30, 30]);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% ${30 + shift * 0.15}%, #0E2B1E 0%, ${BG} 58%, #030504 100%)`,
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: -180,
          left: -80 + shift * 0.3,
          width: 22,
          height: 2300,
          backgroundColor: CRIMSON,
          opacity: 0.18,
          transform: "rotate(16deg)",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: -180,
          right: -90 - shift * 0.3,
          width: 12,
          height: 2300,
          backgroundColor: AMBER,
          opacity: 0.22,
          transform: "rotate(16deg)",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 188,
          left: 64,
          right: 64,
          display: "flex",
          justifyContent: "space-between",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 4,
          color: `${CREAM}88`,
        }}
      >
        <span>PO RACHMAN 7X</span>
        <span style={{ color: GOLD }}>#7xGank</span>
      </div>
    </AbsoluteFill>
  );
};

const ShotHook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s1 = spring({ frame, fps, config: { damping: 13, stiffness: 180 } });
  const s2 = spring({ frame: frame - 14, fps, config: { damping: 14, stiffness: 150 } });
  const fadeOut = interpolate(frame, [96, 108], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 72px" }}>
      <div
        style={{
          padding: "10px 28px",
          borderRadius: 999,
          border: `1.5px solid ${AMBER}`,
          backgroundColor: "rgba(244,180,36,0.12)",
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 22,
          fontWeight: 800,
          letterSpacing: 5,
          color: AMBER,
          marginBottom: 30,
          opacity: s1,
        }}
      >
        OPEN ORDER CUSTOM LIVERY
      </div>
      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 88,
          fontWeight: 900,
          color: CREAM,
          textAlign: "center",
          lineHeight: 1.05,
          transform: `scale(${interpolate(s1, [0, 1], [1.18, 1])})`,
          opacity: s1,
        }}
      >
        JASA LIVERY
        <br />
        <span style={{ color: GOLD }}>IDBS BUS</span>
      </div>
      <div
        style={{
          marginTop: 34,
          padding: "18px 42px",
          borderRadius: 20,
          backgroundColor: CRIMSON,
          border: `2px solid ${AMBER}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 44,
          fontWeight: 900,
          color: CREAM,
          letterSpacing: 1,
          transform: `translateY(${interpolate(s2, [0, 1], [40, 0])}px)`,
          opacity: s2,
        }}
      >
        MULAI Rp5K / UNIT
      </div>
      <div
        style={{
          marginTop: 28,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 24,
          letterSpacing: 3,
          color: MUTED,
          textAlign: "center",
          opacity: s2,
        }}
      >
        JB5 SHD • SDD • R25 • JULUKAN DEPAN • HD 2048px
      </div>
    </AbsoluteFill>
  );
};

const ShotPortfolio: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const items = [
    { img: "assets/p_jb5.png", title: "JB5 SHD • PO & JULUKAN", tag: "REGULER" },
    { img: "assets/sdd_side_full.png", title: "JB5 SDD • SLEEPER EDITION", tag: "NEW" },
    { img: "assets/p_r25_scania.png", title: "SKYLANDER R25 • SCANIA GRIFFIN", tag: "COLLAB" },
    { img: "assets/p_sdd_srb.png", title: "JB5 SDD × SPONSOR BRAND", tag: "SPONSOR" },
  ];
  const fadeOut = interpolate(frame, [202, 216], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 56px", gap: 20 }}>
      <StepperBar step={1} />
      <div
        style={{
          marginTop: 60,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 38,
          fontWeight: 900,
          color: CREAM,
          letterSpacing: 2,
          marginBottom: 8,
        }}
      >
        SEMUA BODI <span style={{ color: GOLD }}>BISA CUSTOM</span>
      </div>
      {items.map((it, idx) => {
        const p = spring({ frame: frame - idx * 18, fps, config: { damping: 14, stiffness: 150 } });
        const fromX = idx % 2 === 0 ? -160 : 160;
        return (
          <div
            key={it.title}
            style={{
              width: 960,
              padding: 14,
              borderRadius: 20,
              backgroundColor: SURFACE,
              border: `1.5px solid ${GOLD}55`,
              boxShadow: "0 16px 40px rgba(0,0,0,0.55)",
              transform: `translateX(${interpolate(p, [0, 1], [fromX, 0])}px)`,
              opacity: p,
            }}
          >
            <div style={{ width: "100%", height: 190, overflow: "hidden", borderRadius: 12, backgroundColor: "#040706" }}>
              <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </div>
            <div
              style={{
                marginTop: 10,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                fontFamily: "DejaVu Sans, Arial, sans-serif",
                padding: "0 6px",
              }}
            >
              <span style={{ color: CREAM, fontSize: 22, fontWeight: 800 }}>{it.title}</span>
              <span
                style={{
                  color: BG,
                  backgroundColor: it.tag === "NEW" ? AMBER : GOLD,
                  padding: "4px 14px",
                  borderRadius: 999,
                  fontSize: 16,
                  fontWeight: 900,
                  letterSpacing: 1.5,
                }}
              >
                {it.tag}
              </span>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const ShotPricing: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p1 = spring({ frame, fps, config: { damping: 14, stiffness: 145 } });
  const p2 = spring({ frame: frame - 18, fps, config: { damping: 14, stiffness: 145 } });
  const p3 = spring({ frame: frame - 36, fps, config: { damping: 14, stiffness: 145 } });
  const fadeOut = interpolate(frame, [202, 216], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const box = (p: number, accent: string, highlight = false): React.CSSProperties => ({
    width: 920,
    padding: "30px 36px",
    borderRadius: 24,
    backgroundColor: highlight ? "#11291E" : SURFACE,
    border: `2px solid ${accent}`,
    boxShadow: "0 20px 55px rgba(0,0,0,0.6)",
    transform: `translateY(${interpolate(p, [0, 1], [48, 0])}px) scale(${interpolate(p, [0, 1], [0.95, 1])})`,
    opacity: p,
    fontFamily: "DejaVu Sans, Arial, sans-serif",
  });

  return (
    <AbsoluteFill style={{ opacity: fadeOut, justifyContent: "center", alignItems: "center", padding: "0 64px", gap: 28 }}>
      <StepperBar step={2} />
      <div
        style={{
          marginTop: 40,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 44,
          fontWeight: 900,
          color: CREAM,
          letterSpacing: 2,
          marginBottom: 8,
        }}
      >
        PRICE LIST <span style={{ color: GOLD }}>SIMPEL & JELAS</span>
      </div>

      <div style={box(p1, `${GOLD}88`)}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <span style={{ fontSize: 22, fontWeight: 800, color: GOLD, letterSpacing: 2 }}>01 / FULL CUSTOM</span>
          <span style={{ fontSize: 52, fontWeight: 900, color: CREAM }}>Rp5K<span style={{ fontSize: 24, color: MUTED }}> / unit</span></span>
        </div>
        <div style={{ marginTop: 12, fontSize: 22, color: MUTED, lineHeight: 1.45 }}>
          Warna bebas • Nama PO & logo • Julukan depan • Lirik belakang • File HD 2048px Solid
        </div>
      </div>

      <div style={box(p2, AMBER, true)}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <span style={{ fontSize: 22, fontWeight: 800, color: AMBER, letterSpacing: 2 }}>02 / PAKET ARMADA</span>
          <span style={{ padding: "5px 16px", borderRadius: 999, backgroundColor: CRIMSON, color: CREAM, fontSize: 16, fontWeight: 800, letterSpacing: 1 }}>
            HEMAT Rp20K
          </span>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
          <span style={{ fontSize: 24, color: CREAM, fontWeight: 700 }}>10 Unit Livery Sekaligus</span>
          <span style={{ fontSize: 54, fontWeight: 900, color: GOLD }}>Rp30K</span>
        </div>
        <div style={{ marginTop: 8, fontSize: 21, color: "#D4DFD9" }}>
          Cuma Rp3K per unit — cocok buat PO & armada besar
        </div>
      </div>

      <div style={box(p3, "rgba(255,255,255,0.22)")}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <div style={{ fontSize: 20, fontWeight: 800, color: AMBER, letterSpacing: 2 }}>ADD-ON</div>
            <div style={{ fontSize: 30, fontWeight: 800, color: CREAM, marginTop: 4 }}>Revisi Total</div>
          </div>
          <span style={{ fontSize: 44, fontWeight: 900, color: CREAM }}>Rp3K<span style={{ fontSize: 22, color: MUTED }}> / unit</span></span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const ShotCTA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 13, stiffness: 150 } });
  const pulse = 1 + Math.sin(frame / 6) * 0.025;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 72px" }}>
      <StepperBar step={3} />
      <div
        style={{
          marginTop: 40,
          width: 920,
          height: 280,
          borderRadius: 24,
          overflow: "hidden",
          border: `2px solid ${GOLD}88`,
          marginBottom: 42,
          boxShadow: "0 24px 65px rgba(0,0,0,0.7)",
          transform: `scale(${interpolate(enter, [0, 1], [0.9, 1])})`,
          opacity: enter,
        }}
      >
        <Img src={staticFile("assets/p_r25_dark.png")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>

      <div
        style={{
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 64,
          fontWeight: 900,
          color: CREAM,
          textAlign: "center",
          lineHeight: 1.08,
          opacity: enter,
        }}
      >
        SIAP BIKIN ARMADA
        <br />
        <span style={{ color: GOLD }}>MAKIN STANDOUT?</span>
      </div>

      <div
        style={{
          marginTop: 42,
          padding: "22px 58px",
          borderRadius: 999,
          backgroundColor: CRIMSON,
          border: `3px solid ${AMBER}`,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 36,
          fontWeight: 900,
          letterSpacing: 3,
          color: CREAM,
          boxShadow: "0 18px 50px rgba(204,24,38,0.45)",
          transform: `scale(${pulse * interpolate(enter, [0, 1], [0.85, 1])})`,
          opacity: enter,
        }}
      >
        DM TIKTOK SEKARANG
      </div>

      <div
        style={{
          marginTop: 30,
          fontFamily: "DejaVu Sans, Arial, sans-serif",
          fontSize: 22,
          letterSpacing: 3,
          color: MUTED,
          textAlign: "center",
          opacity: enter,
        }}
      >
        FORMAT REQUEST: BODI • NAMA PO • WARNA • JULUKAN
      </div>
    </AbsoluteFill>
  );
};

export const PromoJasaLivery: React.FC = () => {
  return (
    <AbsoluteFill>
      <EditorialBg />

      {/* SFX Timeline */}
      <Sequence from={0}><Audio src={staticFile("sfx/riser.wav")} volume={0.42} /></Sequence>
      <Sequence from={10}><Audio src={staticFile("sfx/impact.wav")} volume={0.68} /></Sequence>
      <Sequence from={108}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.55} /></Sequence>
      <Sequence from={126}><Audio src={staticFile("sfx/pop.wav")} volume={0.45} /></Sequence>
      <Sequence from={144}><Audio src={staticFile("sfx/pop.wav")} volume={0.45} /></Sequence>
      <Sequence from={162}><Audio src={staticFile("sfx/pop.wav")} volume={0.45} /></Sequence>
      <Sequence from={324}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.55} /></Sequence>
      <Sequence from={342}><Audio src={staticFile("sfx/click.wav")} volume={0.5} /></Sequence>
      <Sequence from={360}><Audio src={staticFile("sfx/click.wav")} volume={0.5} /></Sequence>
      <Sequence from={540}><Audio src={staticFile("sfx/impact.wav")} volume={0.65} /></Sequence>

      {/* 4 Crisp Editorial Shots (24s @ 30fps) */}
      <Sequence from={0} durationInFrames={108}><ShotHook /></Sequence>
      <Sequence from={108} durationInFrames={216}><ShotPortfolio /></Sequence>
      <Sequence from={324} durationInFrames={216}><ShotPricing /></Sequence>
      <Sequence from={540} durationInFrames={180}><ShotCTA /></Sequence>
    </AbsoluteFill>
  );
};
