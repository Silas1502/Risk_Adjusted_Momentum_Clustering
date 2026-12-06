"use client";

import { useState } from "react";
import {
  CartesianGrid,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import type {
  ClusterCentroid,
  FinancialClusterPoint,
  MarketClusterPoint,
  PCAInfo,
} from "@/types";
import {
  formatDecimal,
  formatPercent,
  formatVndBillions,
  getClusterMeta,
} from "@/lib/format";

type ClusterPoint = MarketClusterPoint | FinancialClusterPoint;

interface ScatterDatum {
  pca_x: number;
  pca_y: number;
  isCentroid?: boolean;
  centroid?: ClusterCentroid;
  point?: ClusterPoint;
}

function isMarketPoint(p: ClusterPoint): p is MarketClusterPoint {
  return "as_of_date" in p;
}

function CustomTooltip({
  active,
  payload,
  axisPrefix = "PC",
}: {
  active?: boolean;
  payload?: Array<{ payload: ScatterDatum }>;
  axisPrefix?: "LD" | "PC";
}) {
  if (!active || !payload || payload.length === 0) return null;
  const item = payload[0].payload;

  if (item.isCentroid && item.centroid) {
    const c = item.centroid;
    return (
      <div className="bg-white border border-slate-300 rounded-md shadow-sm p-3 text-xs space-y-1 max-w-xs">
        <div className="font-bold text-slate-900">
          Tâm cụm: {c.cluster_label}
        </div>
        <div className="text-slate-600">Số lượng: {c.count} mã</div>
        <div className="font-mono text-slate-500">
          {axisPrefix}1: {formatDecimal(c.pca_x, 3)} · {axisPrefix}2:{" "}
          {formatDecimal(c.pca_y, 3)}
        </div>
      </div>
    );
  }

  const p = item.point;
  if (!p) return null;
  const meta = getClusterMeta(p.cluster_label);

  return (
    <div className="bg-white border border-slate-300 rounded-md shadow-sm p-3 text-xs space-y-1.5 min-w-[230px]">
      <div className="flex items-center justify-between gap-2 border-b border-slate-100 pb-1">
        <span className="font-bold text-slate-900">
          {p.ticker} {p.exchange ? `(${p.exchange})` : ""}
        </span>
        <span
          className={`px-1.5 py-0.5 rounded border text-[10px] font-medium ${meta.badgeClass}`}
        >
          {meta.viLabel}
        </span>
      </div>
      <div className="font-mono text-[11px] text-slate-500">
        {isMarketPoint(p) ? "LD" : "PC"}1: {formatDecimal(p.pca_x, 2)} ·{" "}
        {isMarketPoint(p) ? "LD" : "PC"}2: {formatDecimal(p.pca_y, 2)}
      </div>

      {isMarketPoint(p) ? (
        <div className="grid grid-cols-2 gap-x-3 gap-y-0.5 pt-1 text-[11px]">
          <span className="text-slate-500">mom_21:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.mom_21)}
          </span>
          <span className="text-slate-500">mom_126:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.mom_126)}
          </span>
          <span className="text-slate-500">mom_252:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.mom_252)}
          </span>
          <span className="text-slate-500">vol_63:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.vol_63)}
          </span>
          <span className="text-slate-500">downside_vol_63:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.downside_vol_63)}
          </span>
          <span className="text-slate-500">mdd_126:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.mdd_126)}
          </span>
          <span className="text-slate-500">beta_126:</span>
          <span className="text-right font-mono text-slate-800">
            {formatDecimal(p.beta_126)}
          </span>
          <span className="text-slate-500">liquidity_21:</span>
          <span className="text-right font-mono text-slate-800">
            {formatVndBillions(p.liquidity_21, "tỷ/ngày")}
          </span>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-x-3 gap-y-0.5 pt-1 text-[11px]">
          <span className="text-slate-500">ROE TTM:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.roe_ttm)}
          </span>
          <span className="text-slate-500">ROA TTM:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.roa_ttm)}
          </span>
          <span className="text-slate-500">Biên LN ròng:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.net_margin)}
          </span>
          <span className="text-slate-500">TT Doanh thu:</span>
          <span className="text-right font-mono text-slate-800">
            {formatPercent(p.revenue_growth)}
          </span>
          <span className="text-slate-500">Nợ / VCSH:</span>
          <span className="text-right font-mono text-slate-800">
            {formatDecimal(p.debt_to_equity)}
          </span>
          <span className="text-slate-500">Thanh toán HH:</span>
          <span className="text-right font-mono text-slate-800">
            {formatDecimal(p.current_ratio)}
          </span>
          <span className="text-slate-500">F-Score:</span>
          <span className="text-right font-mono text-slate-800">
            {p.f_score !== null && p.f_score !== undefined
              ? p.f_score.toFixed(0)
              : "N/A"}
          </span>
          <span className="text-slate-500">usable_from_date:</span>
          <span className="text-right font-mono text-slate-800">
            {p.usable_from_date ?? "N/A"}
          </span>
        </div>
      )}
    </div>
  );
}

export function ClusterScatterChart({
  system,
  items,
  centroids,
  pcaInfo,
}: {
  system: "market" | "financial";
  items: ClusterPoint[];
  centroids: ClusterCentroid[];
  pcaInfo: PCAInfo | null;
}) {
  const [isolatedClusterId, setIsolatedClusterId] = useState<number | null>(
    null
  );

  // Group points by cluster_id preserving order
  const groupsMap = new Map<
    number,
    { clusterId: number; label: string; color: string; data: ScatterDatum[] }
  >();

  for (const pt of items) {
    const cid = pt.cluster_id ?? -1;
    const label = pt.cluster_label || `Cụm ${cid}`;
    if (!groupsMap.has(cid)) {
      const meta = getClusterMeta(label);
      groupsMap.set(cid, {
        clusterId: cid,
        label: meta.viLabel,
        color: meta.color,
        data: [],
      });
    }
    groupsMap.get(cid)!.data.push({
      pca_x: pt.pca_x,
      pca_y: pt.pca_y,
      point: pt,
    });
  }

  const groups = Array.from(groupsMap.values());
  const centroidData: ScatterDatum[] = centroids.map((c) => ({
    pca_x: c.pca_x,
    pca_y: c.pca_y,
    isCentroid: true,
    centroid: c,
  }));

  const isLda = pcaInfo?.projection_method === "LDA_2D" || system === "market";
  const axisPrefix: "LD" | "PC" = isLda ? "LD" : "PC";
  const pc1Label =
    pcaInfo?.axis_labels?.PC1 ||
    (isLda ? "LD1 (Trục phân biệt 1)" : "PC1 (Thành phần chính 1)");
  const pc2Label =
    pcaInfo?.axis_labels?.PC2 ||
    (isLda ? "LD2 (Trục phân biệt 2)" : "PC2 (Thành phần chính 2)");
  const varTotal =
    pcaInfo?.total_explained_variance != null
      ? isLda
        ? ` · Tỷ lệ phân tách 3 cụm: ${(
            pcaInfo.total_explained_variance * 100
          ).toFixed(1)}%`
        : ` · Tổng phương sai giải thích: ${(
            pcaInfo.total_explained_variance * 100
          ).toFixed(1)}%`
      : "";

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-5 flex flex-col">
      <div className="flex flex-wrap items-start justify-between gap-2 mb-3">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            Phân cụm tại kỳ snapshot (
            {isLda ? "LDA 2D: LD1 – LD2" : "PCA 2D: PC1 – PC2"})
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            {system === "market"
              ? "Chiếu tách cụm cố định 9 đặc trưng Động lượng – Rủi ro chuẩn hóa T1"
              : "Chiếu cố định 9 đặc trưng Tài chính B-PIT chuẩn hóa T1"}
            {varTotal}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          {groups.map((g) => {
            const isSelected = isolatedClusterId === g.clusterId;
            const isDimmed =
              isolatedClusterId !== null && isolatedClusterId !== g.clusterId;
            return (
              <button
                key={g.clusterId}
                type="button"
                onClick={() =>
                  setIsolatedClusterId((prev) =>
                    prev === g.clusterId ? null : g.clusterId
                  )
                }
                title="Bấm để cô lập / hiện lại cụm này"
                className={`flex items-center gap-1.5 px-2 py-1 rounded-full border transition-all cursor-pointer ${
                  isSelected
                    ? "bg-slate-900 text-white border-slate-900 shadow-xs"
                    : isDimmed
                    ? "bg-slate-50 text-slate-400 border-slate-200 opacity-60 hover:opacity-100"
                    : "bg-white text-slate-700 border-slate-200 hover:border-slate-400"
                }`}
              >
                <span
                  className="w-2.5 h-2.5 rounded-full inline-block shrink-0"
                  style={{ backgroundColor: g.color }}
                />
                <span className="font-medium">{g.label}</span>
              </button>
            );
          })}
          {isolatedClusterId !== null && (
            <button
              type="button"
              onClick={() => setIsolatedClusterId(null)}
              className="px-2 py-1 rounded-full border border-slate-300 bg-slate-100 text-slate-700 hover:bg-slate-200 font-medium cursor-pointer"
            >
              Hiện tất cả
            </button>
          )}
          {centroidData.length > 0 && (
            <div className="flex items-center gap-1.5 pl-1">
              <span className="w-3 h-3 rounded-full bg-white border-2 border-slate-900 inline-block" />
              <span className="text-slate-700 font-medium">
                Tâm cụm (centroid)
              </span>
            </div>
          )}
        </div>
      </div>

      {items.length === 0 ? (
        <div className="h-[340px] flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Không có điểm dữ liệu hợp lệ tại snapshot này.
        </div>
      ) : (
        <div className="h-[430px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart margin={{ top: 18, right: 16, bottom: 28, left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis
                type="number"
                dataKey="pca_x"
                name={axisPrefix + "1"}
                tick={{ fontSize: 11, fill: "#475569" }}
                stroke="#94a3b8"
                label={{
                  value: pc1Label,
                  position: "insideBottom",
                  offset: -16,
                  style: { fontSize: 11, fill: "#334155", fontWeight: 500 },
                }}
              />
              <YAxis
                type="number"
                dataKey="pca_y"
                name={axisPrefix + "2"}
                tick={{ fontSize: 11, fill: "#475569" }}
                stroke="#94a3b8"
                label={{
                  value: pc2Label,
                  angle: -90,
                  position: "insideLeft",
                  offset: 4,
                  style: {
                    fontSize: 10,
                    fill: "#334155",
                    fontWeight: 500,
                    textAnchor: "middle",
                  },
                }}
              />
              <ZAxis range={[14, 14]} />
              <Tooltip
                cursor={{ strokeDasharray: "3 3" }}
                content={<CustomTooltip axisPrefix={axisPrefix} />}
              />
              {[...groups]
                .sort((a, b) => {
                  const aSel = a.clusterId === isolatedClusterId ? 1 : 0;
                  const bSel = b.clusterId === isolatedClusterId ? 1 : 0;
                  return aSel - bSel;
                })
                .map((g) => {
                  const isDimmed =
                    isolatedClusterId !== null &&
                    isolatedClusterId !== g.clusterId;
                  const opacity =
                    isolatedClusterId === null ? 0.58 : isDimmed ? 0.08 : 0.88;
                  return (
                    <Scatter
                      key={g.clusterId}
                      name={g.label}
                      data={g.data}
                      fill={g.color}
                      fillOpacity={opacity}
                      isAnimationActive={false}
                    />
                  );
                })}
              {centroidData.length > 0 && (
                <Scatter
                  name="Tâm cụm"
                  data={
                    isolatedClusterId === null
                      ? centroidData
                      : centroidData.filter(
                          (c) => c.centroid?.cluster_id === isolatedClusterId
                        )
                  }
                  fill="#ffffff"
                  stroke="#0f172a"
                  strokeWidth={2.5}
                  isAnimationActive={false}
                  shape={(props: unknown) => {
                    const { cx, cy } = props as { cx?: number; cy?: number };
                    if (typeof cx !== "number" || typeof cy !== "number") {
                      return <g />;
                    }
                    return (
                      <circle
                        cx={cx}
                        cy={cy}
                        r={7}
                        fill="#ffffff"
                        stroke="#0f172a"
                        strokeWidth={2.5}
                      />
                    );
                  }}
                />
              )}
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
