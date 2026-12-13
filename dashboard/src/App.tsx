import { useEffect, useState } from "react";
import { Chart, type Series } from "./Chart";
import {
  carrierName,
  configLabel,
  day,
  frac,
  month,
  num,
  pct,
  pText,
  pval,
  sentence,
} from "./format";
import type {
  Backtest,
  Data,
  Metric,
  Model,
  MetricAccuracy,
  Placebo,
  Robustness,
} from "./types";

const REPO = "https://github.com/lukaadzic/container-nowcast";
const MODELS: Model[] = ["naive", "seasonal", "dl"];
const MODEL_LABEL: Record<Model, string> = {
  naive: "naive",
  seasonal: "seasonal",
  dl: "dl",
};
const SERIES_NAME: Record<Model, string> = {
  dl: "dl nowcast",
  naive: "naive (last quarter)",
  seasonal: "seasonal (same quarter last year)",
};

const lowest = (values: number[]) => Math.min(...values);

/* ---------- finding ---------- */

function Finding({ d }: { d: Data }) {
  const rev = d.accuracy.revenue;
  const m = (k: Model) => rev.models[k].pooled.mape;
  const dm = rev.dm.naive.pooled;
  const bt = d.backtest;
  const { low, high } = bt.boot_ci95_net_ret;
  const worse = m("dl") > m("naive");
  const spansZero = low < 0 && high > 0;
  const names = d.sample.carriers.map(carrierName).join(", ");
  return (
    <p className="finding">
      Out of sample, across {rev.models.dl.pooled.n} carrier-quarters ({names};
      fiscal periods {month(d.sample.first_fiscal_period_end)} to{" "}
      {month(d.sample.last_fiscal_period_end)}), the freight-based model (dl)
      has a pooled revenue MAPE of {pct(m("dl"))}, against {pct(m("naive"))} for
      the naive last-quarter baseline and {pct(m("seasonal"))} for the seasonal
      baseline. It {worse ? "loses to" : "beats"} the naive baseline
      (Diebold-Mariano {pText(dm.p_value)}, {dm.n} quarters). The pre-earnings
      backtest made {bt.n_trades} trades with a hit rate of{" "}
      {frac(bt.hit_rate.value, 0)} and a mean net return of{" "}
      {frac(bt.mean_net_ret.value)} per trade; the 95% bootstrap interval runs
      from {frac(low)} to {frac(high)}
      {spansZero ? " and includes zero" : " and excludes zero"}.
    </p>
  );
}

/* ---------- carrier charts ---------- */

function CarrierSection({ d }: { d: Data }) {
  const [id, setId] = useState(d.carriers[0].id);
  const c = d.carriers.find((x) => x.id === id) ?? d.carriers[0];
  const name = carrierName(c.id);
  const n = c.oos.period.length;
  const range = `${month(c.oos.period[0])} to ${month(c.oos.period[n - 1])}`;

  const build = (metric: "revenue" | "rate"): Series[] => [
    {
      kind: "actual",
      name: "actual (reported)",
      x: c.actual.period,
      y: c.actual[metric],
    },
    ...(["naive", "seasonal", "dl"] as Model[]).map((m) => ({
      kind: m,
      name: SERIES_NAME[m],
      x: c.oos.period,
      y: c.oos[`${metric}_${m}` as const],
    })),
  ];
  const mapes = (metric: Metric) =>
    MODELS.map(
      (m) => `${MODEL_LABEL[m]} ${pct(d.accuracy[metric].models[m].carriers[c.id].mape)}`,
    ).join(", ");

  return (
    <section aria-labelledby="carriers-h">
      <h2 id="carriers-h">Actual vs nowcast by carrier</h2>
      <div className="tabs" role="group" aria-label="Carrier">
        {d.carriers.map((x) => (
          <button
            key={x.id}
            type="button"
            aria-pressed={x.id === c.id}
            onClick={() => setId(x.id)}
          >
            {carrierName(x.id)}
          </button>
        ))}
      </div>
      <p className="note">
        {name}: {n} out-of-sample nowcasts, fiscal periods {range}. Actual
        series shows all {c.actual.period.length} reported periods in the
        panel; nowcast series start once the model has enough history.
      </p>

      <figure>
        <figcaption>
          Revenue per TEU, USD, {name} (n = {n}, out of sample)
        </figcaption>
        <Chart
          series={build("rate")}
          prefix="$"
          label={`Line chart of ${name} revenue per TEU in US dollars, reported against the dl, naive and seasonal nowcasts, ${n} out-of-sample quarters.`}
        />
        <p className="summary">
          Mean absolute percentage error, revenue per TEU: {mapes("rate_per_teu")}.
        </p>
      </figure>

      <figure>
        <figcaption>
          Revenue, USD billions, {name} (n = {n}, out of sample)
        </figcaption>
        <Chart
          series={build("revenue")}
          divisor={1e9}
          prefix="$"
          suffix="bn"
          label={`Line chart of ${name} revenue in billions of US dollars, reported against the dl, naive and seasonal nowcasts, ${n} out-of-sample quarters.`}
        />
        <p className="summary">
          Mean absolute percentage error, revenue: {mapes("revenue")}.
        </p>
      </figure>
    </section>
  );
}

/* ---------- accuracy ---------- */

function MapeRow({
  label,
  rev,
  rate,
  n,
  id,
}: {
  label: string;
  rev: MetricAccuracy["models"];
  rate: MetricAccuracy["models"];
  n: number;
  id: string | null;
}) {
  const get = (a: MetricAccuracy["models"], m: Model) =>
    id ? a[m].carriers[id].mape : a[m].pooled.mape;
  const cells = (a: MetricAccuracy["models"], key: string) => {
    const vals = MODELS.map((m) => get(a, m));
    const best = lowest(vals);
    return vals.map((v, i) => (
      <td key={key + i} className={v === best ? "best" : undefined}>
        {num(v, 1)}
      </td>
    ));
  };
  return (
    <tr>
      <th scope="row">{label}</th>
      {cells(rev, "r")}
      {cells(rate, "t")}
      <td>{n}</td>
    </tr>
  );
}

function AccuracySection({ d }: { d: Data }) {
  const { revenue, rate_per_teu: rate } = d.accuracy;
  return (
    <section aria-labelledby="accuracy-h">
      <h2 id="accuracy-h">Forecast accuracy</h2>
      <div className="scroll" tabIndex={0} role="region" aria-label="Accuracy table">
        <table>
          <caption>
            Mean absolute percentage error (MAPE, %), out of sample, expanding
            window, {revenue.models.dl.pooled.n} carrier-quarters. Lower is
            better; the lowest value in each group is bold.
          </caption>
          <thead>
            <tr>
              <td rowSpan={2} />
              <th scope="colgroup" colSpan={3}>
                Revenue
              </th>
              <th scope="colgroup" colSpan={3}>
                Revenue per TEU
              </th>
              <th scope="col" rowSpan={2}>
                n
              </th>
            </tr>
            <tr>
              {[0, 1].flatMap((g) =>
                MODELS.map((m) => (
                  <th key={`${g}${m}`} scope="col">
                    {MODEL_LABEL[m]}
                  </th>
                )),
              )}
            </tr>
          </thead>
          <tbody>
            {d.sample.carriers.map((id) => (
              <MapeRow
                key={id}
                id={id}
                label={carrierName(id)}
                rev={revenue.models}
                rate={rate.models}
                n={revenue.models.dl.carriers[id].n}
              />
            ))}
            <MapeRow
              id={null}
              label="Pooled"
              rev={revenue.models}
              rate={rate.models}
              n={revenue.models.dl.pooled.n}
            />
          </tbody>
        </table>
      </div>

      <div className="scroll" tabIndex={0} role="region" aria-label="Significance table">
        <table>
          <caption>
            Does dl beat the baselines? Diebold-Mariano test on pooled
            absolute-error differences (a small p-value with dl worse means the
            baseline is better), and the share of carrier-quarters in which dl
            was closer to the reported value. Out of sample.
          </caption>
          <thead>
            <tr>
              <td rowSpan={2} />
              <th scope="colgroup" colSpan={2}>
                DM p-value, dl vs
              </th>
              <th scope="colgroup" colSpan={2}>
                dl closer than
              </th>
            </tr>
            <tr>
              <th scope="col">naive</th>
              <th scope="col">seasonal</th>
              <th scope="col">naive</th>
              <th scope="col">seasonal</th>
            </tr>
          </thead>
          <tbody>
            {(
              [
                ["Revenue", revenue],
                ["Revenue per TEU", rate],
              ] as const
            ).map(([label, a]) => (
              <tr key={label}>
                <th scope="row">{label}</th>
                <td>
                  {pval(a.dm.naive.pooled.p_value)} (n = {a.dm.naive.pooled.n})
                </td>
                <td>
                  {pval(a.dm.seasonal.pooled.p_value)} (n ={" "}
                  {a.dm.seasonal.pooled.n})
                </td>
                <td>
                  {frac(a.beat_share.naive.share, 0)} (n = {a.beat_share.naive.n})
                </td>
                <td>
                  {frac(a.beat_share.seasonal.share, 0)} (n ={" "}
                  {a.beat_share.seasonal.n})
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

/* ---------- backtest ---------- */

function BacktestSection({
  b,
  cutoffDays,
}: {
  b: Backtest;
  cutoffDays: number | null;
}) {
  const rows: [string, string][] = [
    ["Trades", String(b.n_trades)],
    ["Quarters", String(b.n_quarters)],
    ["Hit rate", frac(b.hit_rate.value, 1)],
    ["Mean gross return per trade", frac(b.mean_gross_ret.value)],
    ["Mean net return per trade", frac(b.mean_net_ret.value)],
    ["t-statistic, net return", num(b.t_stat_net_ret.value, 2)],
    [
      `Bootstrap 95% interval, net return (${b.boot_ci95_net_ret.n_boot.toLocaleString("en-US")} resamples)`,
      `${frac(b.boot_ci95_net_ret.low)} to ${frac(b.boot_ci95_net_ret.high)}`,
    ],
    [
      "Excess return on signal: slope, t, p",
      `${num(b.excess_on_signal.slope, 3)}, ${num(b.excess_on_signal.t, 2)}, ${num(b.excess_on_signal.p, 2)}`,
    ],
  ];
  return (
    <section aria-labelledby="backtest-h">
      <h2 id="backtest-h">Pre-earnings backtest</h2>
      <p className="note">
        Long or short each carrier on the sign of its nowcast surprise against
        the seasonal baseline. Costs {b.assumptions.cost_bps_per_side} bps per side. Enter at the
        first close after the cutoff
        {cutoffDays !== null && ` (${cutoffDays} trading days before results)`},
        exit at the first close after the results date, against an equal-weight
        basket of the other carriers. Trades entered {day(b.first_entry)} to exits{" "}
        {day(b.last_exit)}.
      </p>
      <div className="scroll" tabIndex={0} role="region" aria-label="Backtest table">
        <table className="kv">
          <caption>
            Backtest summary, {b.n_trades} trades, {b.assumptions.sample}.
          </caption>
          <tbody>
            {rows.map(([k, v]) => (
              <tr key={k}>
                <th scope="row">{k}</th>
                <td>{v}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

/* ---------- robustness ---------- */

function PlaceboTable({ p }: { p: Placebo }) {
  const rows: [string, number, number, number, (x: number) => string][] = [
    ["Hit rate", p.hit_rate_p2_5, p.hit_rate_p97_5, p.actual_hit_rate, (x) => frac(x, 1)],
    ["Mean net return per trade", p.mean_net_ret_p2_5, p.mean_net_ret_p97_5, p.actual_mean_net_ret, (x) => frac(x)],
    ["dl revenue MAPE (%)", p.dl_revenue_mape_p2_5, p.dl_revenue_mape_p97_5, p.actual_dl_revenue_mape, (x) => num(x, 1)],
  ];
  return (
    <div className="scroll" tabIndex={0} role="region" aria-label="Placebo table">
      <table>
        <caption>
          Placebo: {p.n_draws.toLocaleString("en-US")} random draws (seed{" "}
          {p.seed}). The 2.5th to 97.5th percentile range of the placebo
          against the actual result.
        </caption>
        <thead>
          <tr>
            <td />
            <th scope="col">2.5th pct</th>
            <th scope="col">97.5th pct</th>
            <th scope="col">Actual</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(([label, lo, hi, actual, f]) => (
            <tr key={label}>
              <th scope="row">{label}</th>
              <td>{f(lo)}</td>
              <td>{f(hi)}</td>
              <td>{f(actual)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function RobustnessSection({ r }: { r: Robustness }) {
  const mape3 = (key: "revenue_mape" | "rate_mape") => (
    <>
      {MODELS.map((m) => (
        <th key={key + m} scope="col">
          {MODEL_LABEL[m]}
        </th>
      ))}
    </>
  );
  return (
    <section aria-labelledby="robust-h">
      <h2 id="robust-h">Robustness</h2>
      <p className="note">{sentence(r.note)}</p>
      <div className="scroll" tabIndex={0} role="region" aria-label="Robustness table">
        <table className="wide">
          <caption>
            Alternative specifications, out of sample. MAPE in %. One row per
            configuration; n is the number of quarters and trades in that
            configuration.
          </caption>
          <thead>
            <tr>
              <th scope="col" rowSpan={2}>Configuration</th>
              <th scope="col" rowSpan={2}>Quarters</th>
              <th scope="colgroup" colSpan={3}>Revenue MAPE</th>
              <th scope="colgroup" colSpan={3}>Rate MAPE</th>
              <th scope="colgroup" colSpan={2}>DM p, dl vs</th>
              <th scope="col" rowSpan={2}>Trades</th>
              <th scope="col" rowSpan={2}>Hit rate</th>
              <th scope="col" rowSpan={2}>Mean net</th>
              <th scope="col" rowSpan={2}>t</th>
              <th scope="col" rowSpan={2}>Bootstrap 95%</th>
            </tr>
            <tr>
              {mape3("revenue_mape")}
              {mape3("rate_mape")}
              <th scope="col">naive</th>
              <th scope="col">seasonal</th>
            </tr>
          </thead>
          <tbody>
            {r.configs.map((c) => (
              <tr key={c.name}>
                <th scope="row">{configLabel(c)}</th>
                <td>{c.n_quarters}</td>
                {MODELS.map((m) => (
                  <td key={"v" + m}>{num(c.revenue_mape[m], 1)}</td>
                ))}
                {MODELS.map((m) => (
                  <td key={"t" + m}>{num(c.rate_mape[m], 1)}</td>
                ))}
                <td>{pval(c.dm_p_dl_vs_naive)}</td>
                <td>{pval(c.dm_p_dl_vs_seasonal)}</td>
                <td>{c.n_trades}</td>
                <td>{frac(c.hit_rate, 0)}</td>
                <td>{frac(c.mean_net_ret)}</td>
                <td>{num(c.t_stat_net_ret, 2)}</td>
                <td>
                  {frac(c.boot_low)} to {frac(c.boot_high)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <PlaceboTable p={r.placebo} />
    </section>
  );
}

/* ---------- page ---------- */

function Models({ d }: { d: Data }) {
  return (
    <section aria-labelledby="models-h">
      <h2 id="models-h">What is being compared</h2>
      <dl>
        <dt>dl</dt>
        <dd>
          Per-carrier ridge regression of revenue per TEU on lagged monthly
          readings of the BLS deep-sea freight PPI, refit on an expanding
          window. Revenue is the predicted rate times same-quarter-last-year
          volume.
        </dd>
        <dt>naive</dt>
        <dd>The most recent reported quarter, carried forward.</dd>
        <dt>seasonal</dt>
        <dd>The same quarter one year earlier.</dd>
      </dl>
      <p className="note">
        Every nowcast uses only data public at its cutoff date, shortly before
        the earnings release. {sentence(d.sample.note)}
      </p>
    </section>
  );
}

export function App() {
  const [data, setData] = useState<Data | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    fetch("/data.json")
      .then((r) => (r.ok ? (r.json() as Promise<Data>) : Promise.reject(r.status)))
      .then(setData)
      .catch(() => setFailed(true));
  }, []);

  return (
    <>
      <header>
        <h1>Container carrier nowcast</h1>
        <p className="lede">
          Can a public freight price index predict container carrier revenue
          before the earnings release?
        </p>
        {data && <Finding d={data} />}
      </header>
      <main>
        {failed && <p role="alert">Could not load data.json.</p>}
        {!data && !failed && <p className="note">Loading results.</p>}
        {data && (
          <>
            <Models d={data} />
            <CarrierSection d={data} />
            <AccuracySection d={data} />
            <BacktestSection
              b={data.backtest}
              cutoffDays={
                data.robustness?.configs.find((c) => c.name === "headline")
                  ?.cutoff_days ?? null
              }
            />
            {data.robustness && <RobustnessSection r={data.robustness} />}
          </>
        )}
      </main>
      <footer>
        <p>
          Code and method:{" "}
          <a href={REPO}>github.com/lukaadzic/container-nowcast</a>.
        </p>
        <p>
          Data: company filings (revenue and volume), BLS producer price index
          for deep-sea freight via FRED and ALFRED (first-release vintages), Yahoo
          Finance prices.
        </p>
        <p>Not investment advice.</p>
      </footer>
    </>
  );
}
