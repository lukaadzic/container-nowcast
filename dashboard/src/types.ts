export type Model = "dl" | "naive" | "seasonal";
export type Metric = "revenue" | "rate_per_teu";

export interface Errors {
  mae: number;
  mape: number;
  n: number;
}
export interface Dm {
  dm_stat: number;
  mean_diff: number;
  n: number;
  p_value: number;
}
export interface MetricAccuracy {
  beat_share: Record<"naive" | "seasonal", { n: number; share: number }>;
  dm: Record<
    "naive" | "seasonal",
    { carriers: Record<string, Dm>; pooled: Dm }
  >;
  models: Record<Model, { carriers: Record<string, Errors>; pooled: Errors }>;
}

export interface Carrier {
  id: string;
  actual: { period: string[]; revenue: number[]; rate: number[] };
  oos: {
    period: string[];
  } & Record<`${"revenue" | "rate"}_${Model}`, number[]>;
}

export interface Backtest {
  assumptions: { cost_bps_per_side: number; sample: string; window: string };
  boot_ci95_net_ret: { high: number; low: number; n: number; n_boot: number };
  excess_on_signal: { n: number; p: number; slope: number; t: number };
  hit_rate: { n: number; value: number };
  mean_gross_ret: { n: number; value: number };
  mean_net_ret: { n: number; value: number };
  n_quarters: number;
  n_trades: number;
  t_stat_net_ret: { n: number; value: number };
  first_entry: string;
  last_exit: string;
}

export interface Mape3 {
  naive: number;
  seasonal: number;
  dl: number;
}
export interface RobustnessConfig {
  name: string;
  group: string;
  cutoff_days: number;
  max_lag_periods: number;
  n_quarters: number;
  revenue_mape: Mape3;
  rate_mape: Mape3;
  dm_p_dl_vs_naive: number;
  dm_p_dl_vs_seasonal: number;
  n_trades: number;
  hit_rate: number;
  mean_net_ret: number;
  t_stat_net_ret: number;
  boot_low: number;
  boot_high: number;
}
export interface Placebo {
  n_draws: number;
  seed: number;
  hit_rate_p2_5: number;
  hit_rate_p97_5: number;
  mean_net_ret_p2_5: number;
  mean_net_ret_p97_5: number;
  dl_revenue_mape_p2_5: number;
  dl_revenue_mape_p97_5: number;
  actual_hit_rate: number;
  actual_mean_net_ret: number;
  actual_dl_revenue_mape: number;
}
export interface Robustness {
  configs: RobustnessConfig[];
  placebo: Placebo;
  note: string;
}

export interface Data {
  sample: {
    carriers: string[];
    first_fiscal_period_end: string;
    last_fiscal_period_end: string;
    n: number;
    note: string;
  };
  carriers: Carrier[];
  accuracy: { revenue: MetricAccuracy; rate_per_teu: MetricAccuracy };
  backtest: Backtest;
  robustness: Robustness | null;
  mechanism: Mechanism;
}

export interface Corr {
  corr: number;
  low: number;
  high: number;
  n: number;
}

export interface Mechanism {
  freight_by_quarter: Record<string, number>;
  lead_lag: { by_k: Record<string, Record<string, Corr>> };
  pass_through: {
    by_carrier: Record<
      string,
      { b: number; lambda: number; lambda_se: number; half_life_quarters: number | null; n: number }
    >;
  };
  rematch: {
    dl_chg: { revenue_mape: number; n: number };
    naive_same_quarters: { revenue_mape: number };
    dm_vs_naive: { p_value: number; n: number };
  };
}
