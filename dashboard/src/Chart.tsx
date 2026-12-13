import { useEffect, useRef, useState } from "react";

export type SeriesKind = "actual" | "dl" | "naive" | "seasonal";

export interface Series {
  kind: SeriesKind;
  name: string;
  x: string[];
  y: number[];
}

interface Props {
  series: Series[];
  label: string;
  /** Divide values by this before plotting. */
  divisor?: number;
  prefix?: string;
  suffix?: string;
}

const HEIGHT = 320;

/** Re-render charts when the OS switches between light and dark. */
function useSchemeVersion() {
  const [version, setVersion] = useState(0);
  useEffect(() => {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const bump = () => setVersion((v) => v + 1);
    mq.addEventListener("change", bump);
    return () => mq.removeEventListener("change", bump);
  }, []);
  return version;
}

const token = (style: CSSStyleDeclaration, name: string) =>
  style.getPropertyValue(name).trim();

export function Chart({
  series,
  label,
  divisor = 1,
  prefix = "",
  suffix = "",
}: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const scheme = useSchemeVersion();

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    let cancelled = false;

    // Plotly is large; load it after the text and tables have rendered.
    import("plotly.js-basic-dist-min").then(({ default: Plotly }) => {
      if (cancelled) return;
      const css = getComputedStyle(document.documentElement);
      const colour: Record<SeriesKind, string> = {
        actual: token(css, "--actual"),
        dl: token(css, "--accent"),
        naive: token(css, "--base"),
        seasonal: token(css, "--base"),
      };
      const line: Record<SeriesKind, object> = {
        actual: { color: colour.actual, width: 2 },
        dl: { color: colour.dl, width: 2 },
        naive: { color: colour.naive, width: 1.5 },
        seasonal: { color: colour.seasonal, width: 1.5, dash: "dot" },
      };
      const traces = series.map((s) => ({
        type: "scatter",
        mode: s.kind === "actual" ? "lines" : "lines+markers",
        name: s.name,
        x: s.x,
        y: s.y.map((v) => v / divisor),
        line: line[s.kind],
        marker: { size: 5, color: colour[s.kind] },
        hovertemplate: `${prefix}%{y:,.1f}${suffix}`,
      }));
      const axis = {
        gridcolor: token(css, "--grid"),
        gridwidth: 1,
        linecolor: token(css, "--rule"),
        zeroline: false,
        tickfont: { color: token(css, "--muted") },
        fixedrange: true,
      };
      const layout = {
        height: HEIGHT,
        margin: { l: 56, r: 8, t: 8, b: 72 },
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        font: {
          family: token(css, "--mono"),
          size: 12,
          color: token(css, "--muted"),
        },
        xaxis: { ...axis, type: "date", showgrid: false, tickformat: "%Y" },
        yaxis: {
          ...axis,
          tickprefix: prefix,
          ticksuffix: suffix,
          tickformat: ",.0f",
        },
        legend: {
          orientation: "h",
          x: 0,
          y: -0.18,
          yanchor: "top",
          font: { color: token(css, "--fg") },
        },
        hovermode: "x unified",
        hoverlabel: {
          bgcolor: token(css, "--bg"),
          bordercolor: token(css, "--rule"),
          font: { color: token(css, "--fg"), size: 12 },
        },
      };
      Plotly.react(el, traces, layout, {
        displayModeBar: false,
        displaylogo: false,
        responsive: true,
        staticPlot: false,
      });
    });

    return () => {
      cancelled = true;
    };
  }, [series, divisor, prefix, suffix, scheme]);

  useEffect(() => {
    const el = ref.current;
    return () => {
      if (el) import("plotly.js-basic-dist-min").then((m) => m.default.purge(el));
    };
  }, []);

  return (
    <div
      ref={ref}
      className="chart"
      role="img"
      aria-label={label}
      style={{ height: HEIGHT }}
    />
  );
}
