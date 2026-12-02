import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/fonts";
import raw from "./song.json";

const data = raw as any;
loadFont({ family: "Baloo", url: staticFile("Baloo2.ttf"), weight: "800" });
export const FONT = "Baloo, sans-serif";
const INK = "#4f3270";
export const RAINBOW = ["#eb4034", "#ff9600", "#f0be00", "#3caa46", "#288ce6", "#9650c8"];
export const OUT = "#50321e";

type Line = { t0: number; t1: number; text: string; toks: [number, number][]; props: string[]; duck: string; fx: string[]; section: string };
const lines: Line[] = data.lines;

// ---------------------------------------------------------------- helpers
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sprite = (name: string) => staticFile(`sp/${name.split("@")[0].replace(":", "_")}.png`);
const currentLine = (t: number) => {
  for (let i = 0; i < lines.length; i++) {
    const end = i + 1 < lines.length ? lines[i + 1].t0 - 0.12 : lines[i].t1 + 0.4;
    if (t >= lines[i].t0 - 0.12 && t < end) return { ln: t > lines[i].t1 + 0.3 ? null : lines[i], i };
  }
  return { ln: null as Line | null, i: -1 };
};

// ---------------------------------------------------------------- background
export const Background: React.FC<{ t: number; w: number; h: number; sky?: [string, string] }> = ({ t, w, h, sky = ["#8fd3ff", "#e6f7ff"] }) => {
  const clouds = [0, 1, 2, 3, 4].map((i) => {
    const speed = 14 + i * 6; const y = h * (0.07 + (i % 3) * 0.08); const s = 0.6 + (i % 3) * 0.3;
    const x = ((i * w * 0.31 + t * speed) % (w + 500)) - 250;
    return (
      <g key={i} transform={`translate(${x},${y}) scale(${s})`} opacity={0.95}>
        {[[0, 30, 60], [55, 0, 70], [120, 25, 60], [60, 40, 75]].map(([cx, cy, r], j) => <circle key={j} cx={cx} cy={cy} r={r} fill="#fff" />)}
      </g>
    );
  });
  const grass = Array.from({ length: Math.round(w / 22) }, (_, i) => {
    const x = i * 22 + random(`g${i}`) * 12; const base = h * 0.86 + Math.sin(x / 260) * h * 0.03 + 30;
    const sway = Math.sin(t * 2.2 + x / 140) * 9; const len = 26 + random(`gl${i}`) * 28;
    return <path key={i} d={`M${x},${base} q${sway / 2},${-len / 2} ${sway},${-len}`} stroke={i % 3 ? "#5fb848" : "#4aa53a"} strokeWidth={6} strokeLinecap="round" fill="none" />;
  });
  const flowers = Array.from({ length: Math.round(w / 140) }, (_, i) => {
    const x = (i + 0.5) * 140 + random(`f${i}`) * 60; const y = h * 0.9 + random(`fy${i}`) * h * 0.08;
    const col = ["#ff82aa", "#ffd23c", "#ffffff", "#ff9b4a", "#b48cff"][i % 5]; const rot = Math.sin(t * 1.6 + i) * 12;
    return (
      <g key={i} transform={`translate(${x},${y}) rotate(${rot})`}>
        <path d="M0,0 L0,40" stroke="#3f9a35" strokeWidth={5} />
        {[0, 72, 144, 216, 288].map((a) => <ellipse key={a} cx={0} cy={-13} rx={9} ry={14} fill={col} transform={`rotate(${a + t * 20})`} />)}
        <circle r={8} fill="#ffcf3c" stroke={OUT} strokeWidth={2} />
      </g>
    );
  });
  const butterflies = [0, 1, 2].map((i) => {
    const x = w * (0.2 + 0.3 * i) + Math.sin(t * 0.5 + i * 2) * w * 0.12; const y = h * (0.35 + 0.1 * i) + Math.sin(t * 1.3 + i) * h * 0.06;
    const flap = Math.abs(Math.sin(t * 14 + i)); const c = ["#ff8fc6", "#7fc8ff", "#ffd34d"][i];
    return (
      <g key={i} transform={`translate(${x},${y}) rotate(${Math.sin(t * 2 + i) * 15})`}>
        <ellipse cx={-14 * flap} cy={-6} rx={16 * flap + 2} ry={14} fill={c} stroke={OUT} strokeWidth={2} />
        <ellipse cx={14 * flap} cy={-6} rx={16 * flap + 2} ry={14} fill={c} stroke={OUT} strokeWidth={2} />
        <ellipse cx={0} cy={0} rx={3} ry={12} fill={OUT} />
      </g>
    );
  });
  return (
    <svg width={w} height={h} style={{ position: "absolute" }}>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={sky[0]} /><stop offset="1" stopColor={sky[1]} /></linearGradient>
        <radialGradient id="glow"><stop offset="0" stopColor="#fff3a0" stopOpacity="0.9" /><stop offset="1" stopColor="#fff3a0" stopOpacity="0" /></radialGradient>
      </defs>
      <rect width={w} height={h} fill="url(#sky)" />
      <g transform={`translate(${w - 170},150)`}>
        <circle r={230} fill="url(#glow)" />
        <g transform={`rotate(${t * 12})`}>{Array.from({ length: 12 }, (_, i) => <rect key={i} x={-9} y={-150} width={18} height={50} rx={9} fill="#ffd84a" transform={`rotate(${i * 30})`} />)}</g>
        <circle r={88} fill="#ffdc50" stroke="#f3a91f" strokeWidth={6} />
        <circle cx={-30} cy={-8} r={9} fill={OUT} /><circle cx={30} cy={-8} r={9} fill={OUT} />
        <path d="M-28,24 Q0,48 28,24" stroke={OUT} strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
      {clouds}
      <path d={`M0,${h * 0.78} Q${w * 0.3},${h * 0.64} ${w * 0.62},${h * 0.8} L${w * 0.62},${h} L0,${h} Z`} fill="#98d86e" />
      <path d={`M${w * 0.35},${h * 0.84} Q${w * 0.75},${h * 0.68} ${w},${h * 0.8} L${w},${h} L${w * 0.35},${h} Z`} fill="#7cc85c" />
      <rect y={h * 0.88} width={w} height={h * 0.12} fill="#6dbb4f" />
      {grass}{flowers}{butterflies}
    </svg>
  );
};

// ---------------------------------------------------------------- Bắp (vector rig, 400x480 local units)
export const Duck: React.FC<{ x: number; y: number; s: number; t: number; mouth: number; act: string; beatPhase: number; lt: number }> = ({ x, y, s, t, mouth, act, beatPhase, lt }) => {
  const b = Math.abs(Math.sin(Math.PI * beatPhase)); const land = 1 - b;
  let dy = -b * 26, tilt = Math.sin(t * 2.4) * 4, sx = 1 + 0.05 * land, sy = 1 - 0.05 * land, wing = 15 + 35 * b, dx = 0;
  let eyes: "open" | "happy" | "wide" = (t % 3.6) < 0.13 ? "happy" : "open";
  if (act === "jump") { dy = -b * 80; wing = 30 + 50 * b; if (b > 0.6) eyes = "happy"; }
  if (act === "wave") { wing = 30 + 40 * Math.sin(t * 10); dy = -b * 12; }
  if (act === "walk") { dx = Math.sin(lt * 1.4) * 150; tilt = Math.sin(t * 9) * 6; dy = -Math.abs(Math.sin(t * 9)) * 14; }
  if (act === "spin") { tilt = lt < 1.2 ? Math.sin(clamp(lt / 1.2) * Math.PI) * 360 : Math.sin(t * 3) * 6; }
  if (act === "surprised") { eyes = "wide"; wing = 60; }
  const eye = (cx: number) => eyes === "happy"
    ? <path d={`M${cx - 18},150 Q${cx},128 ${cx + 18},150`} stroke={OUT} strokeWidth={7} fill="none" strokeLinecap="round" />
    : eyes === "wide"
      ? <g><ellipse cx={cx} cy={140} rx={23} ry={31} fill="#fff" stroke={OUT} strokeWidth={4} /><circle cx={cx} cy={140} r={11} fill={OUT} /></g>
      : <g><ellipse cx={cx} cy={142} rx={18} ry={26} fill="#2d2020" /><circle cx={cx - 5} cy={130} r={7} fill="#fff" /><circle cx={cx + 6} cy={153} r={3.5} fill="#fff" /></g>;
  const m = clamp(mouth);
  const body = (stroke: boolean) => {
    const st = stroke ? { stroke: OUT, strokeWidth: 16 } : {};
    return (
      <g>
        <ellipse cx={152} cy={448} rx={38} ry={22} fill="#ff8c28" {...st} /><ellipse cx={248} cy={448} rx={38} ry={22} fill="#ff8c28" {...st} />
        <ellipse cx={200} cy={345} rx={140} ry={105} fill="#ffd02d" {...st} />
        <g transform={`rotate(-20 70 340)`}><ellipse cx={70} cy={340} rx={40} ry={55} fill="#f5b219" {...st} /></g>
        {[[186, 46, 14, 28], [207, 36, 14, 31], [228, 46, 14, 28]].map(([cx, cy, rx, ry], i) =>
          <ellipse key={i} cx={cx} cy={cy + Math.sin(t * 6 + i) * 2} rx={rx} ry={ry} fill="#fa9f1e" {...st} />)}
        <ellipse cx={200} cy={160} rx={110} ry={110} fill="#ffd02d" {...st} />
      </g>
    );
  };
  return (
    <g transform={`translate(${x + dx},${y + dy}) scale(${s * sx},${s * sy}) rotate(${tilt}) translate(-200,-300)`}>
      {body(true)}{body(false)}
      <ellipse cx={200} cy={370} rx={75} ry={70} fill="#fff0aa" />
      <g transform={`rotate(${-wing} 300 320)`}>
        <ellipse cx={340} cy={320} rx={48} ry={50} fill="#f5b219" stroke={OUT} strokeWidth={8} />
      </g>
      <ellipse cx={129} cy={190} rx={21} ry={14} fill="#ff8c96" opacity={0.8} /><ellipse cx={271} cy={190} rx={21} ry={14} fill="#ff8c96" opacity={0.8} />
      {eye(158)}{eye(243)}
      <ellipse cx={200} cy={205 + m * 6} rx={25} ry={4 + m * 22} fill="#962832" />
      <ellipse cx={200} cy={214 + m * 18} rx={28} ry={11} fill="#e6691e" stroke={OUT} strokeWidth={3} />
      <ellipse cx={200} cy={184} rx={37} ry={17} fill="#ff8c28" stroke={OUT} strokeWidth={3} />
      <ellipse cx={190} cy={176} rx={10} ry={4} fill="#ffc896" />
    </g>
  );
};

// ---------------------------------------------------------------- props, fx
const Props: React.FC<{ ln: Line; t: number; fps: number; w: number; h: number; beatPhase: number; area: [number, number, number] }> = ({ ln, t, fps, w, h, beatPhase, area }) => {
  const [x0, x1, ay] = area; const n = ln.props.length; const dur = ln.t1 - ln.t0;
  return (
    <>
      {ln.props.map((p, i) => {
        const count = p.includes("@count"); const big = p.includes("@big"); const talk = p.includes("@talk");
        const appear = ln.t0 + (count ? (i * dur * 0.75) / n : i * 0.12);
        const f = (t - appear) * fps; if (f < 0) return null;
        const sc = spring({ frame: f, fps, config: { damping: 9, stiffness: 140 } });
        const out = clamp((ln.t1 + 0.05 - t) / 0.3);
        const size = Math.min(big ? 460 : 300, ((x1 - x0) / n) * 0.86);
        const cx = x0 + ((x1 - x0) * (i + 0.5)) / n;
        const hop = Math.abs(Math.sin(Math.PI * (beatPhase + i * 0.25))) * (talk ? 34 : 20);
        const squash = talk ? 1 + 0.06 * Math.sin(t * 30) : 1;
        return (
          <Img key={i} src={sprite(p)} style={{
            position: "absolute", left: cx - size / 2, top: ay - size / 2 - hop, width: size, height: size, objectFit: "contain",
            transform: `scale(${sc * out * (2 - squash)}, ${sc * out * squash}) rotate(${Math.sin(t * 2 + i) * 6}deg)`,
            filter: "drop-shadow(0 12px 10px rgba(0,0,0,0.18))",
          }} />
        );
      })}
    </>
  );
};

const Particles: React.FC<{ kind: string; t: number; t0: number; x: number; y: number; w: number; h: number }> = ({ kind, t, t0, x, y, w, h }) => {
  const k = t - t0;
  if (kind === "notes") return <>{Array.from({ length: 7 }, (_, i) => {
    const ph = (t * 0.45 + i / 7) % 1; return <Img key={i} src={sprite("note")} style={{ position: "absolute", width: 60, left: x + (i - 3) * 70 + Math.sin(ph * 6 + i) * 30, top: y - 150 - ph * 400, opacity: (1.3 - ph * 1.3) * clamp(k * 2), transform: `rotate(${Math.sin(ph * 5 + i) * 18}deg)` }} />;
  })}</>;
  if (kind === "hearts") return <>{Array.from({ length: 9 }, (_, i) => {
    const ph = (t * 0.3 + i / 9) % 1; return <Img key={i} src={sprite("shape_heart")} style={{ position: "absolute", width: 70, left: w * (0.08 + 0.84 * ((i * 0.37) % 1)) + Math.sin(ph * 5 + i) * 40, top: h * (1 - ph * 0.95), opacity: (1.2 - ph) * clamp(k * 2) }} />;
  })}</>;
  if (kind === "confetti" || kind === "sparkle") return <>{Array.from({ length: 36 }, (_, i) => {
    const a = random(`a${i}${t0}`) * Math.PI * 2; const v = 300 + random(`v${i}${t0}`) * 500; const kk = k % 1.6;
    const px = w * 0.5 + Math.cos(a) * v * kk; const py = h * 0.35 + Math.sin(a) * v * kk + 420 * kk * kk;
    return <div key={i} style={{ position: "absolute", left: px, top: py, width: 16, height: 26, borderRadius: 5, background: RAINBOW[i % 6], opacity: clamp(1.4 - kk), transform: `rotate(${kk * 720 + i * 40}deg)` }} />;
  })}</>;
  return null;
};

// ---------------------------------------------------------------- karaoke
const Karaoke: React.FC<{ ln: Line; next: Line | null; t: number; fps: number; w: number; h: number }> = ({ ln, next, t, fps, w, h }) => {
  const words = ln.text.split(" "); const size = w > h ? 84 : 66;
  const enter = spring({ frame: (t - ln.t0 + 0.12) * fps, fps, config: { damping: 12 } });
  return (
    <div style={{ position: "absolute", left: w * 0.03, width: w * 0.94, top: h * (w > h ? 0.775 : 0.68), padding: "18px 10px 14px", borderRadius: 40,
      background: "rgba(255,255,255,0.55)", backdropFilter: "blur(6px)", textAlign: "center", fontFamily: FONT, transform: `translateY(${(1 - enter) * 60}px)`, opacity: enter }}>
      <div style={{ fontSize: size, fontWeight: 800, lineHeight: 1.15 }}>
        {words.map((wd, i) => {
          const [ts, dd] = ln.toks[i] || [ln.t1, 0.3]; const on = t >= ts; const act = t >= ts && t < ts + dd;
          const pop = act ? 1 + 0.18 * Math.sin(clamp((t - ts) / Math.min(dd, 0.35)) * Math.PI) : 1;
          return <span key={i} style={{ display: "inline-block", margin: "0 0.16em", color: on ? "#ffcf2a" : "#ffffff", transform: `scale(${pop}) translateY(${act ? -10 : 0}px)`,
            WebkitTextStroke: `${size / 11}px ${on ? "#e0462e" : INK}`, paintOrder: "stroke fill" as any }}>{wd}</span>;
        })}
      </div>
      {next && <div style={{ fontSize: size * 0.48, color: INK, opacity: 0.75, marginTop: 4, fontWeight: 800 }}>{next.text}</div>}
    </div>
  );
};

// ---------------------------------------------------------------- composition
export const Song: React.FC = () => {
  const frame = useCurrentFrame(); const { fps, width: w, height: h } = useVideoConfig();
  const t = frame / fps; const beat = data.beat as number; const beatPhase = (t / beat) % 1;
  const portrait = h > w;
  const { ln, i } = currentLine(t);
  const first = lines[0]; const last = lines[lines.length - 1];
  const mouth = (data.mouth as number[])[frame] || 0;
  const duckPos = portrait ? { x: w * 0.5, y: h * 0.5, s: 1.0 } : { x: w * 0.2, y: h * 0.55, s: 1.1 };
  const area: [number, number, number] = portrait ? [w * 0.06, w * 0.94, h * 0.24] : [w * 0.4, w * 0.95, h * 0.42];
  // camera: gentle zoom-in on chorus
  const chorusAmt = ln && ln.section === "chorus" ? spring({ frame: (t - ln.t0) * fps, fps, config: { damping: 20 } }) : 0;
  const cam = 1 + 0.045 * chorusAmt + 0.01 * Math.sin(t * 0.7);
  const inTitle = t < first.t0 - 0.15; const inEnd = t > last.t1 + 0.3;
  const title = data.title as string;
  return (
    <AbsoluteFill style={{ backgroundColor: "#bfe7ff", overflow: "hidden" }}>
      <Audio src={staticFile("mix.wav")} />
      <AbsoluteFill style={{ transform: `scale(${cam})`, transformOrigin: "50% 60%" }}>
        <Background t={t} w={w} h={h} />
        {ln && <Props ln={ln} t={t} fps={fps} w={w} h={h} beatPhase={beatPhase} area={area} />}
        <svg width={w} height={h} style={{ position: "absolute" }}>
          <Duck x={duckPos.x} y={duckPos.y} s={duckPos.s * (inTitle || inEnd ? 1.25 : 1)} t={t} mouth={inTitle || inEnd ? 0 : mouth}
            act={inTitle || inEnd ? "wave" : ln ? ln.duck : "dance"} beatPhase={beatPhase} lt={ln ? t - ln.t0 : 0} />
        </svg>
        {ln && ln.fx.map((f) => <Particles key={f} kind={f} t={t} t0={ln.t0} x={duckPos.x} y={duckPos.y} w={w} h={h} />)}
        {!ln && !inTitle && !inEnd && <Particles kind="notes" t={t} t0={0} x={duckPos.x} y={duckPos.y} w={w} h={h} />}
      </AbsoluteFill>
      {inTitle && (
        <div style={{ position: "absolute", left: portrait ? 0 : w * 0.36, width: portrait ? w : w * 0.6, top: portrait ? h * 0.62 : h * 0.22, textAlign: "center", fontFamily: FONT, fontWeight: 800 }}>
          <div style={{ fontSize: portrait ? 120 : 150 }}>
            {title.split("").map((c, k) => {
              const d = spring({ frame: frame - 2 - k * 1.2, fps, config: { damping: 11, stiffness: 180 } });
              return <span key={k} style={{ display: "inline-block", whiteSpace: "pre", color: RAINBOW[k % 6], transform: `translateY(${(1 - d) * -300}px) rotate(${Math.sin(t * 3 + k) * 4}deg)`,
                WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" as any, textShadow: "0 8px 12px rgba(0,0,0,0.2)" }}>{c}</span>;
            })}
          </div>
          <div style={{ fontSize: 64, color: "#288ce6", WebkitTextStroke: "8px #fff", paintOrder: "stroke fill" as any, opacity: clamp((t - 0.5) * 3) }}>{data.sub}</div>
        </div>
      )}
      {inEnd && (
        <div style={{ position: "absolute", left: portrait ? 0 : w * 0.36, width: portrait ? w : w * 0.6, top: portrait ? h * 0.62 : h * 0.28, textAlign: "center", fontFamily: FONT, fontWeight: 800 }}>
          <div style={{ fontSize: 140, transform: `scale(${spring({ frame: (t - last.t1 - 0.3) * fps, fps, config: { damping: 8 } })})` }}>
            {"Bé hát hay quá!".split("").map((c, k) => <span key={k} style={{ color: RAINBOW[k % 6], whiteSpace: "pre", WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" as any }}>{c}</span>)}
          </div>
          <Particles kind="confetti" t={t} t0={last.t1 + 0.3} x={0} y={0} w={w} h={h} />
        </div>
      )}
      {ln && <Karaoke ln={ln} next={i + 1 < lines.length && lines[i + 1].t0 - ln.t1 < 0.5 ? lines[i + 1] : null} t={t} fps={fps} w={w} h={h} />}
      <div style={{ position: "absolute", right: 24, bottom: 10, fontFamily: FONT, fontWeight: 800, fontSize: 40, color: "#f09600", WebkitTextStroke: "6px #fff", paintOrder: "stroke fill" as any }}>Vịt Con Bắp</div>
    </AbsoluteFill>
  );
};
