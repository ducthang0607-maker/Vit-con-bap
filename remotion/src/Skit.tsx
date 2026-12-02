import React from "react";
import { AbsoluteFill, Audio, Img, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Background, Duck, FONT, OUT, RAINBOW } from "./Song";

type Act = { kind: string; target: string; t: number };
type Ev = { who: string; text: string; t0: number; t1: number };
export type SkitData = { id: string; title: string; theme: string; cast: Record<string, any[]>; events: Ev[]; acts: Act[]; total: number; mouth: [string, number][] };

const SKY: Record<string, [string, string]> = { meadow: ["#8fd3ff", "#e6f7ff"], sunset: ["#ffb49a", "#ffe9b8"], mint: ["#9ee8d6", "#eafff8"] };
const SPRITE: Record<string, string> = { cat: "animal_cat", frog: "animal_frog", pig: "animal_pig" };
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const pulse = (t: number, a: number, d: number) => (t >= a && t < a + d ? Math.sin(Math.PI * (t - a) / d) : 0);

// ---------------------------------------------------------------- bé Na (local 400 x 600, feet at y=590)
const Kid: React.FC<{ x: number; y: number; s: number; t: number; mouth: number; wave: number; point: number; happy: boolean; lean: number }> =
  ({ x, y, s, t, mouth, wave, point, happy, lean }) => {
    const blink = t % 3.3 < 0.12 || happy;
    const lArm = 20 + Math.sin(t * 1.5) * 4 - wave * (110 + 25 * Math.sin(t * 14));
    const rArm = -20 - Math.sin(t * 1.5 + 1) * 4 - point * 80;
    const eye = (cx: number) => blink
      ? <path d={`M${cx - 16},222 Q${cx},204 ${cx + 16},222`} stroke={OUT} strokeWidth={7} fill="none" strokeLinecap="round" />
      : <g><ellipse cx={cx} cy={218} rx={15} ry={21} fill="#2d2020" /><circle cx={cx - 5} cy={209} r={6} fill="#fff" /><circle cx={cx + 5} cy={227} r={3} fill="#fff" /></g>;
    const m = clamp(mouth);
    const arm = (sx: number, rot: number) => (
      <g transform={`rotate(${rot} ${sx} 318)`}>
        <path d={`M${sx},318 L${sx},420`} stroke={OUT} strokeWidth={36} strokeLinecap="round" />
        <path d={`M${sx},318 L${sx},420`} stroke="#ffd9b8" strokeWidth={24} strokeLinecap="round" />
        <circle cx={sx} cy={428} r={20} fill="#ffd9b8" stroke={OUT} strokeWidth={6} />
      </g>
    );
    return (
      <g transform={`translate(${x},${y}) scale(${s}) rotate(${lean}) translate(-200,-590)`}>
        {[170, 230].map((lx) => <g key={lx}><rect x={lx - 14} y={460} width={28} height={100} rx={12} fill="#ffd9b8" stroke={OUT} strokeWidth={6} />
          <ellipse cx={lx} cy={570} rx={30} ry={17} fill="#e8414f" stroke={OUT} strokeWidth={6} /></g>)}
        {arm(140, lArm)}{arm(260, -rArm)}
        <path d="M150,300 L250,300 Q275,300 285,330 L315,470 Q318,490 296,490 L104,490 Q82,490 85,470 L115,330 Q125,300 150,300 Z" fill="#ff7eb0" stroke={OUT} strokeWidth={8} />
        <path d="M110,440 L290,440" stroke="#fff" strokeWidth={10} strokeDasharray="2 22" strokeLinecap="round" />
        <g transform={`rotate(${Math.sin(t * 3.1) * 9} 112 190)`}><circle cx={74} cy={205} r={44} fill="#4a2c1f" stroke={OUT} strokeWidth={6} /></g>
        <g transform={`rotate(${Math.sin(t * 3.1 + 0.8) * 9} 288 190)`}><circle cx={326} cy={205} r={44} fill="#4a2c1f" stroke={OUT} strokeWidth={6} /></g>
        <circle cx={200} cy={190} r={128} fill="#4a2c1f" stroke={OUT} strokeWidth={8} />
        <ellipse cx={200} cy={214} rx={108} ry={98} fill="#ffdcbf" />
        <path d="M92,190 Q120,100 200,104 Q280,100 308,190 Q262,150 236,150 Q216,175 200,152 Q184,175 164,150 Q138,150 92,190 Z" fill="#4a2c1f" />
        {[96, 304].map((bx) => <g key={bx} transform={`translate(${bx},150) rotate(${bx < 200 ? -20 : 20})`}>
          <path d="M0,0 L-26,-18 L-26,18 Z M0,0 L26,-18 L26,18 Z" fill="#ff4d6d" stroke={OUT} strokeWidth={4} /><circle r={8} fill="#ff4d6d" stroke={OUT} strokeWidth={4} /></g>)}
        <ellipse cx={140} cy={256} rx={20} ry={12} fill="#ff9aa8" opacity={0.75} /><ellipse cx={260} cy={256} rx={20} ry={12} fill="#ff9aa8" opacity={0.75} />
        {eye(160)}{eye(240)}
        {m > 0.08
          ? <g><ellipse cx={200} cy={268} rx={20} ry={6 + m * 16} fill="#9b2c3c" stroke={OUT} strokeWidth={4} /><ellipse cx={200} cy={276 + m * 6} rx={11} ry={5} fill="#ff7a8a" /></g>
          : <path d="M182,262 Q200,280 218,262" stroke={OUT} strokeWidth={6} fill="none" strokeLinecap="round" />}
      </g>
    );
  };

// ---------------------------------------------------------------- composition
const Bubble: React.FC<{ x: number; y: number; text: string; w: number; enter: number; color: string }> = ({ x, y, text, w, enter, color }) => {
  const bw = Math.min(w * 0.8, Math.max(260, text.length * 30 + 80)); const left = Math.max(w * 0.04, Math.min(w * 0.96 - bw, x - bw / 2));
  const tailX = Math.max(left + 50, Math.min(left + bw - 50, x));
  return (
    <div style={{ position: "absolute", left, top: y, width: bw, transform: `translateY(-100%) scale(${enter})`, transformOrigin: `${tailX - left}px 100%` }}>
      <div style={{ background: "#fff", border: `7px solid ${color}`, borderRadius: 46, padding: "22px 30px", fontFamily: FONT, fontWeight: 800, fontSize: 58,
        lineHeight: 1.18, color: "#4f3270", textAlign: "center", boxShadow: "0 10px 24px rgba(0,0,0,0.18)" }}>{text}</div>
      <div style={{ position: "absolute", left: tailX - left - 24, bottom: -36, width: 0, height: 0, borderLeft: "24px solid transparent",
        borderRight: "24px solid transparent", borderTop: `40px solid ${color}` }} />
    </div>
  );
};

export const makeSkit = (data: SkitData): React.FC => () => {
  const frame = useCurrentFrame(); const { fps, width: w, height: h } = useVideoConfig(); const t = frame / fps;
  const [spk, amp] = data.mouth[frame] || ["", 0];
  const acts = (target: string, kind: string) => data.acts.filter((a) => a.target === target && a.kind === kind);
  const since = (a?: Act) => (a ? t - a.t : -1);
  const last = (target: string, kinds: string[]) => data.acts.filter((a) => a.target === target && kinds.includes(a.kind) && a.t <= t).sort((p, q) => q.t - p.t)[0];
  const sp = (f: number, d = 10) => spring({ frame: f * fps, fps, config: { damping: d, stiffness: 150 } });
  // per-character state
  const st = (c: string) => {
    const [cx, cy, cs, hidden] = data.cast[c];
    let vis = hidden ? 0 : 1;
    const lv = last(c, ["appear", "hide"]);
    if (lv) vis = lv.kind === "appear" ? sp(t - lv.t, 9) : 1 - clamp(sp(t - lv.t, 14));
    let x = cx * w, y = cy * h, s = cs * 1.25, rot = 0, sy = 1;
    for (const a of acts(c, "jump")) {
      const k = t - a.t;
      if (k >= 0 && k < 0.14) sy *= 1 - 0.16 * Math.sin(Math.PI * k / 0.28);                        // anticipation: crouch
      else if (k >= 0.14 && k < 0.66) { const q = (k - 0.14) / 0.52; y -= Math.sin(Math.PI * q) * 125; sy *= 1 + 0.1 * Math.cos(Math.PI * q); } // stretch in the air
      else if (k >= 0.66 && k < 0.86) sy *= 1 - 0.14 * Math.sin(Math.PI * (k - 0.66) / 0.2);       // squash on landing
    }
    for (const a of acts(c, "shake")) rot += pulse(t, a.t, 1.2) * Math.sin((t - a.t) * 30) * 10;
    let grow = 0; for (const a of acts(c, "grow")) grow += 0.16 * clamp(sp(t - a.t, 8));
    for (const a of acts(c, "shrink")) grow *= 1 - clamp(sp(t - a.t, 12));
    s *= 1 + grow;
    for (const a of acts(c, "burp")) { const k = pulse(t, a.t, 0.5); sy *= 1 - 0.18 * k; y += k * 20; }
    for (const a of acts(c, "inhale")) { const k = clamp((t - a.t) / 0.9) * (t < a.t + 1.4 ? 1 : 0); sy *= 1 + 0.16 * k; rot -= 8 * k; }
    for (const a of [...acts(c, "sneeze"), ...acts(c, "sneeze_small")]) { const big = a.kind === "sneeze"; const k = pulse(t, a.t, 0.35); rot += (big ? 22 : 8) * k; x += (big ? 40 : 12) * k; sy *= 1 - (big ? 0.15 : 0.05) * k; }
    for (const a of acts(c, "blow")) {
      const k = since(a); if (k >= 0 && k < 3.6) {
        const away = k < 1.0 ? Math.pow(k / 1.0, 0.7) : k < 2.6 ? 1 : 1 - sp(k - 2.6, 9);
        x += away * w * 0.55; y -= away * h * 0.35 * (k < 2.6 ? 1 : 1); rot += away * 540 * (k < 1.0 ? 1 : 0) + (k >= 1 && k < 2.6 ? 540 : 0);
      }
    }
    if (spk === c) { sy *= 1 + 0.04 * Math.sin(t * 30) * amp; }
    sy *= 1 + 0.015 * Math.sin(t * 2.6 + cx * 10);
    return { x, y, s, rot, sy, vis, talking: spk === c ? amp : 0 };
  };
  const sky = SKY[data.theme] || SKY.meadow;
  const ev = data.events.find((e) => t >= e.t0 - 0.05 && t < e.t1 + 0.25);
  const evIdx = ev ? data.events.indexOf(ev) : -1;
  const chars = Object.keys(data.cast);
  const pos: Record<string, { x: number; top: number }> = {};
  const draw = chars.map((c) => {
    const S = st(c); if (S.vis <= 0.01) return null;
    if (c === "na") {
      const wave = acts("na", "wave").reduce((m, a) => Math.max(m, pulse(t, a.t, 1.8) > 0 ? 1 : 0), 0);
      const point = acts("na", "point").reduce((m, a) => Math.max(m, t >= a.t && t < a.t + 1.6 ? 1 : 0), 0);
      const laugh = acts("na", "laugh").some((a) => t >= a.t && t < a.t + 1.4);
      const think = acts("na", "think").some((a) => t >= a.t && t < a.t + 2.4);
      pos[c] = { x: S.x, top: S.y - 560 * S.s };
      return <svg key={c} width={w} height={h} style={{ position: "absolute" }}><g transform={`translate(${S.x} ${S.y}) scale(${2 - S.sy} ${S.sy}) translate(${-S.x} ${-S.y})`}>
        <Kid x={S.x} y={S.y - (laugh ? Math.abs(Math.sin(t * 16)) * 14 : 0)} s={S.s * S.vis} t={t} mouth={S.talking} wave={wave} point={point} happy={laugh}
          lean={S.rot + (think ? Math.sin(t * 2) * 6 : 0)} />
      </g></svg>;
    }
    if (c === "bap") {
      const wave = acts("bap", "wave").some((a) => t >= a.t && t < a.t + 1.8);
      pos[c] = { x: S.x, top: S.y - 470 * S.s };
      return <svg key={c} width={w} height={h} style={{ position: "absolute" }}>
        <g transform={`rotate(${S.rot} ${S.x} ${S.y - 170 * S.s}) translate(${S.x} ${S.y}) scale(${2 - S.sy} ${S.sy}) translate(${-S.x} ${-S.y})`}>
          <Duck x={S.x} y={S.y - 170 * S.s} s={S.s * S.vis} t={t} mouth={S.talking} act={wave ? "wave" : spk === "bap" ? "dance" : "idle"}
            beatPhase={spk === "bap" ? (t * 2) % 1 : 0} lt={0} />
        </g>
      </svg>;
    }
    const size = 380 * S.s; pos[c] = { x: S.x, top: S.y - size };
    return <Img key={c} src={staticFile(`sp/${SPRITE[c]}.png`)} style={{ position: "absolute", left: S.x - size / 2, top: S.y - size, width: size, height: size,
      transform: `scale(${S.vis * (2 - S.sy)}, ${S.vis * S.sy}) rotate(${S.rot}deg)`, transformOrigin: "50% 100%", filter: "drop-shadow(0 14px 10px rgba(0,0,0,0.2))" }} />;
  });
  // fruit gifts: fly from Na to the pig, then get eaten
  const gifts = data.acts.filter((a) => a.kind === "give").map((g, i) => {
    const eat = data.acts.find((a) => a.kind === "eat" && a.target === g.target);
    const k = t - g.t; if (k < 0) return null; const eatK = eat ? t - eat.t : -1; if (eatK > 0.5) return null;
    const na = st("na"); const pig = data.cast.pig ? st("pig") : null; if (!pig) return null;
    const fly = clamp((k - 0.5) / 0.7); const sx = na.x + 120, sy = na.y - 330, ex = pig.x - 40, ey = pig.y - 190 * pig.s;
    const x = sx + (ex - sx) * fly, y = sy + (ey - sy) * fly - Math.sin(Math.PI * fly) * 260;
    const sc = sp(k, 9) * (eatK > 0 ? 1 - clamp(eatK / 0.5) : 1); const size = 190;
    return <Img key={i} src={staticFile(`sp/${g.target.replace(":", "_")}.png`)} style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, transform: `scale(${sc}) rotate(${fly * 360}deg)` }} />;
  });
  // effects
  const fx: React.ReactNode[] = [];
  for (const a of data.acts.filter((a) => ["confetti", "burp", "sneeze", "leaves"].includes(a.kind))) {
    const k = t - a.t; if (k < 0 || k > 1.8) continue;
    const n = a.kind === "leaves" ? 26 : 40;
    for (let i = 0; i < n; i++) {
      const ang = a.kind === "leaves" ? -0.6 + random(`l${i}`) * 0.9 : random(`a${i}${a.t}`) * Math.PI * 2; const v = 500 + random(`v${i}${a.t}`) * 700;
      const ox = a.kind === "confetti" ? w / 2 : st(a.target || "frog").x; const oy = a.kind === "confetti" ? h * 0.35 : st(a.target || "frog").y - 200;
      const px = ox + Math.cos(ang) * v * k, py = oy + Math.sin(ang) * v * k + 500 * k * k;
      fx.push(a.kind === "leaves"
        ? <div key={`${a.t}${i}`} style={{ position: "absolute", left: px, top: py, width: 40, height: 22, borderRadius: "50%", background: i % 2 ? "#5fb848" : "#8fd36a", transform: `rotate(${k * 900 + i * 30}deg)`, opacity: clamp(1.8 - k) }} />
        : <div key={`${a.t}${i}`} style={{ position: "absolute", left: px, top: py, width: 18, height: 28, borderRadius: 6, background: RAINBOW[i % 6], transform: `rotate(${k * 720 + i * 40}deg)`, opacity: clamp(1.6 - k) }} />);
    }
    if (a.kind === "burp" || a.kind === "sneeze") {
      const S = st(a.target); const p = sp(k, 7) * clamp(1.6 - k);
      fx.push(<div key={`big${a.t}`} style={{ position: "absolute", left: S.x - 300, width: 600, top: S.y - 560 * S.s - 160, textAlign: "center", fontFamily: FONT, fontWeight: 800,
        fontSize: a.kind === "burp" ? 170 : 130, color: a.kind === "burp" ? "#ff7a2f" : "#3caa46", WebkitTextStroke: "16px #fff", paintOrder: "stroke fill" as any,
        transform: `scale(${p}) rotate(${-8 + Math.sin(k * 20) * 4}deg)` }}>{a.kind === "burp" ? "Ợ!" : "HẮT XÌ!"}</div>);
    }
  }
  // lily-pad cover over the frog's mouth
  const cover = data.acts.find((a) => a.kind === "cover");
  if (cover && t >= cover.t && t < cover.t + 3.2 && data.cast.frog) {
    const S = st("frog"); const p = sp(t - cover.t, 10) * clamp((cover.t + 3.2 - t) / 0.3);
    fx.push(<svg key="pad" width={w} height={h} style={{ position: "absolute" }}><g transform={`translate(${S.x},${S.y - 120 * S.s}) scale(${p}) rotate(-12)`}>
      <circle r={85} fill="#4caf50" stroke={OUT} strokeWidth={7} /><path d="M0,0 L85,-20 L85,20 Z" fill="#9ee8d6" /><path d="M0,0 L-60,-40 M0,0 L-70,25 M0,0 L10,-80" stroke="#2e7d32" strokeWidth={6} /></g></svg>);
  }
  // think bubble "?"
  const think = data.acts.find((a) => a.kind === "think" && t >= a.t && t < a.t + 2.4);
  const nP = st("na");
  const colors: Record<string, string> = { na: "#ff7eb0", bap: "#f5b219", pig: "#ff9db4", frog: "#5fb848", cat: "#ff9a3c" };
  const titleP = sp(t, 9);
  const focus = (e?: Ev) => { if (!e || !e.who || !data.cast[e.who]) return [w / 2, h * 0.6, 1.0];
    const S = st(e.who); return [S.x, S.y - 260, 1.07]; };
  const cur = data.events.find((e) => t >= e.t0 - 0.05 && t < (data.events[data.events.indexOf(e) + 1]?.t0 ?? 1e9) - 0.05);
  const ci = cur ? data.events.indexOf(cur) : -1;
  const A = focus(ci > 0 ? data.events[ci - 1] : undefined), B = focus(cur);
  const kk = cur ? sp(t - cur.t0, 22) : 0;
  const fxp = A[0] + (B[0] - A[0]) * kk, fyp = A[1] + (B[1] - A[1]) * kk, zoom = A[2] + (B[2] - A[2]) * kk;
  const camX = (w / 2 - fxp) * 0.22 * (zoom - 1) / 0.07, camY = (h * 0.6 - fyp) * 0.12 * (zoom - 1) / 0.07;
  const iris = Math.min(clamp(t / 0.7), clamp((data.total - 0.2 - t) / 0.8));
  const irisR = Math.pow(iris, 0.8) * Math.hypot(w, h) * 0.6;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#1d1530" }}>
      <Audio src={staticFile(`skit-${data.id}.wav`)} />
      <AbsoluteFill style={{ clipPath: `circle(${irisR}px at 50% 55%)` }}>
      <AbsoluteFill style={{ transform: `translate(${camX}px, ${camY}px) scale(${zoom})`, transformOrigin: "50% 60%" }}>
      <Background t={t} w={w} h={h} sky={sky} />
      {draw}{gifts}{fx}
      {think && <div style={{ position: "absolute", left: nP.x + 40, top: nP.y - 760, fontFamily: FONT, fontWeight: 800, fontSize: 170, color: "#ff7a2f",
        WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" as any, transform: `rotate(${Math.sin(t * 5) * 12}deg) translateY(${Math.sin(t * 6) * 12}px)` }}>?</div>}
      </AbsoluteFill>
      {ev && ev.who && pos[ev.who] && (
        <Bubble x={(pos[ev.who].x - w / 2) * zoom + w / 2 + camX} y={Math.max(380, (pos[ev.who].top - 40 - h * 0.6) * zoom + h * 0.6 + camY)}
          text={ev.text} w={w} enter={sp(t - ev.t0 + 0.05, 11)} color={colors[ev.who] || "#9650c8"} />
      )}
      <div style={{ position: "absolute", top: 70, width: w, textAlign: "center", fontFamily: FONT, fontWeight: 800, fontSize: 96, transform: `scale(${titleP})` }}>
        {data.title.split("").map((c, k) => <span key={k} style={{ color: RAINBOW[k % 6], whiteSpace: "pre", WebkitTextStroke: "14px #fff", paintOrder: "stroke fill" as any }}>{c}</span>)}
      </div>
      <div style={{ position: "absolute", right: 24, bottom: 14, fontFamily: FONT, fontWeight: 800, fontSize: 40, color: "#f09600", WebkitTextStroke: "6px #fff", paintOrder: "stroke fill" as any }}>Vịt Con Bắp</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
