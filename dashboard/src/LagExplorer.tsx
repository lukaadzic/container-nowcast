import { useId, useState } from "react";
import { carrierName, num } from "./format";
import type { Data } from "./types";

const W = 1000;
const H = 360;
const PAD = { l: 8, r: 8, t: 16, b: 32 };

// Quarter number since year 0, so series from different sources line up.
const qIndex = (iso: string) =>
  Number(iso.slice(0, 4)) * 4 + Math.floor((Number(iso.slice(5, 7)) - 1) / 3);

// Log, then standardize over the carrier's own quarters, so both series share one scale.
const standardize = (pts: { q: number; v: number }[], q0: number, q1: number) => {
  const l = pts.map((p) => Math.log(p.v));
  const win = l.filter((_, i) => pts[i].q >= q0 && pts[i].q <= q1);
  const m = win.reduce((a, b) => a + b, 0) / win.length;
  const sd = Math.sqrt(win.reduce((a, b) => a + (b - m) ** 2, 0) / win.length);
  return l.map((v) => (v - m) / sd);
};

export function LagExplorer({ d }: { d: Data }) {
  const byK = d.mechanism.lead_lag.by_k;
  const ids = d.carriers.map((c) => c.id).filter((id) => byK[id]);
  const [id, setId] = useState(
    ids.reduce((a, b) =>
      d.carriers.find((c) => c.id === b)!.actual.period.length >
      d.carriers.find((c) => c.id === a)!.actual.period.length
        ? b
        : a,
    ),
  );
  const [k, setK] = useState(0);
  const clip = useId();

  const carrier = d.carriers.find((c) => c.id === id)!;
  const rate = carrier.actual.period.map((p, i) => ({
    q: qIndex(p),
    v: carrier.actual.rate[i],
  }));
  const q0 = rate[0].q;
  const q1 = rate[rate.length - 1].q;
  const freight = Object.entries(d.mechanism.freight_by_quarter)
    .map(([p, v]) => ({ q: qIndex(p), v }))
    .filter((f) => f.q >= q0 - 4 && f.q <= q1 + 4);

  const ks = Object.keys(byK[id]).map(Number).sort((a, b) => a - b);
  const peak = ks.reduce((b, x) => (byK[id][x].corr > byK[id][b].corr ? x : b), ks[0]);
  const r = byK[id][k];

  const x = (q: number) => PAD.l + ((q - q0) / (q1 - q0)) * (W - PAD.l - PAD.r);
  const y = (z: number) => PAD.t + ((2.6 - z) / 5.2) * (H - PAD.t - PAD.b);
  const path = (pts: { q: number; v: number }[]) => {
    const z = standardize(pts, q0, q1);
    return pts.map((p, i) => `${i ? "L" : "M"}${x(p.q).toFixed(1)},${y(z[i]).toFixed(1)}`).join("");
  };
  const step = x(q0 + 1) - x(q0);
  const years = [...new Set(rate.map((p) => Math.floor(p.q / 4)))].filter(
    (yr) => yr * 4 >= q0 && yr * 4 <= q1,
  );

  return (
    <figure className="explorer">
      <div className="explorer-top">
        <div className="legend">
          <span className="key rate">{carrierName(id)} revenue per TEU</span>
          <span className="key index">Freight index</span>
        </div>
        <div className="picker" role="group" aria-label="Carrier">
          {ids.map((c) => (
            <button
              key={c}
              type="button"
              aria-pressed={c === id}
              onClick={() => setId(c)}
            >
              {carrierName(c)}
            </button>
          ))}
        </div>
      </div>

      <svg
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`${carrierName(id)} revenue per TEU and the freight index, both on a log scale and standardized, with the index shifted ${k} quarters.`}
      >
        <defs>
          <clipPath id={clip}>
            <rect x={PAD.l} y={0} width={W - PAD.l - PAD.r} height={H} />
          </clipPath>
        </defs>
        {years.map((yr) => (
          <g key={yr}>
            <line className="tick" x1={x(yr * 4)} x2={x(yr * 4)} y1={PAD.t} y2={H - PAD.b} />
            <text className="year" x={x(yr * 4) + 4} y={H - 10}>
              {yr}
            </text>
          </g>
        ))}
        <g clipPath={`url(#${clip})`}>
          <path className="line rate" d={path(rate)} />
          <g className="shift" style={{ transform: `translateX(${k * step}px)` }}>
            <path className="line index" d={path(freight)} />
          </g>
        </g>
      </svg>

      <div className="control">
        <label htmlFor={`${clip}-k`}>
          {k === 0
            ? "Index as published"
            : `Index shifted ${Math.abs(k)} quarter${Math.abs(k) === 1 ? "" : "s"} ${k < 0 ? "earlier" : "later"}`}
        </label>
        <input
          id={`${clip}-k`}
          type="range"
          min={ks[0]}
          max={ks[ks.length - 1]}
          step={1}
          value={k}
          onChange={(e) => setK(Number(e.target.value))}
        />
        <output htmlFor={`${clip}-k`} className={k === peak ? "fit" : undefined}>
          <span className="r">r = {num(r.corr, 2)}</span>
          <span className="hint">
            {k === peak
              ? "Best fit"
              : `Best fit at ${peak > 0 ? "+" : ""}${num(peak, 0)}`}
          </span>
        </output>
      </div>
      <figcaption>
        r is the correlation of quarterly changes in the index and in{" "}
        {carrierName(id)}'s revenue per TEU at this shift, n = {r.n}. Both lines
        are logged and standardized so their shapes can be compared.
      </figcaption>
    </figure>
  );
}
