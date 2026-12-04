export function isValidNumber(val: number | null | undefined): val is number {
  return typeof val === "number" && Number.isFinite(val);
}

/**
 * Format a decimal ratio (e.g. 0.0684) or already-pct value into Vietnamese-style percentage.
 * When `alreadyPct` is true, value 112.29 renders as "112.29%".
 */
export function formatPercent(
  val: number | null | undefined,
  options?: { decimals?: number; alreadyPct?: boolean; signed?: boolean }
): string {
  if (!isValidNumber(val)) return "N/A";
  const decimals = options?.decimals ?? 2;
  const pct = options?.alreadyPct ? val : val * 100;
  const formatted = pct.toFixed(decimals);
  if (options?.signed && pct > 0) {
    return `+${formatted}%`;
  }
  return `${formatted}%`;
}

export function formatDecimal(
  val: number | null | undefined,
  decimals = 2
): string {
  if (!isValidNumber(val)) return "N/A";
  return val.toLocaleString("en-US", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
}

export function formatInteger(val: number | null | undefined): string {
  if (!isValidNumber(val)) return "N/A";
  return Math.round(val).toLocaleString("en-US");
}

export function formatVndPerShare(val: number | null | undefined): string {
  if (!isValidNumber(val)) return "N/A";
  return `${Math.round(val).toLocaleString("en-US")} đ`;
}

/** Format large VND values (e.g. market_cap, liquidity_21) into tỷ VND or triệu VND. */
export function formatVndBillions(
  val: number | null | undefined,
  suffix = "tỷ"
): string {
  if (!isValidNumber(val)) return "N/A";
  const billions = val / 1_000_000_000;
  if (Math.abs(billions) >= 1) {
    return `${billions.toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })} ${suffix}`;
  }
  const millions = val / 1_000_000;
  return `${millions.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })} triệu`;
}

export function formatSharesMillions(val: number | null | undefined): string {
  if (!isValidNumber(val)) return "N/A";
  const millions = val / 1_000_000;
  return `${millions.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })} triệu`;
}

export function formatQuarterLabel(quarterKey: string): string {
  return quarterKey.replace("_", " ");
}

export function getClusterMeta(label: string | null | undefined): {
  viLabel: string;
  color: string;
  badgeClass: string;
} {
  const normalized = (label || "").toLowerCase();
  if (
    normalized.includes("dẫn dắt") ||
    normalized.includes("dan dat") ||
    normalized.includes("leading")
  ) {
    return {
      viLabel: label || "Dẫn dắt",
      color: "#15803d",
      badgeClass: "bg-emerald-50 text-emerald-800 border-emerald-200",
    };
  }
  if (
    normalized.includes("bình ổn") ||
    normalized.includes("binh on") ||
    normalized.includes("neutral") ||
    normalized.includes("stable")
  ) {
    return {
      viLabel: label || "Bình ổn",
      color: "#2563eb",
      badgeClass: "bg-blue-50 text-blue-800 border-blue-200",
    };
  }
  if (
    normalized.includes("tụt hậu") ||
    normalized.includes("tut hau") ||
    normalized.includes("lagging")
  ) {
    return {
      viLabel: label || "Tụt hậu",
      color: "#c2410c",
      badgeClass: "bg-orange-50 text-orange-800 border-orange-200",
    };
  }
  if (
    normalized.includes("lành mạnh") ||
    normalized.includes("lanh manh") ||
    normalized.includes("healthy")
  ) {
    return {
      viLabel: label || "Lành mạnh",
      color: "#15803d",
      badgeClass: "bg-emerald-50 text-emerald-800 border-emerald-200",
    };
  }
  if (
    normalized.includes("kém hiệu quả") ||
    normalized.includes("kem hieu qua") ||
    normalized.includes("weak") ||
    normalized.includes("inefficient")
  ) {
    return {
      viLabel: label || "Kém hiệu quả",
      color: "#c2410c",
      badgeClass: "bg-orange-50 text-orange-800 border-orange-200",
    };
  }
  return {
    viLabel: label || "N/A",
    color: "#64748b",
    badgeClass: "bg-slate-100 text-slate-600 border-slate-200",
  };
}
