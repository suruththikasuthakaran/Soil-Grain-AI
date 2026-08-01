import { useMemo, useState } from 'react';
import { motion } from 'framer-motion';

const fallbackSieveSizes = ['4.75 mm', '2.36 mm', '1.18 mm', '600 µm', '300 µm', '150 µm', '75 µm'];

function distributionFrom(prediction) {
  const data = prediction?.data ?? prediction?.result ?? prediction ?? {};
  const source = data.grain_size_distribution ?? data.distribution ?? data.predictions ?? data.values;
  const sieveSizes = data.sieve_sizes ?? data.sieves ?? data.sieveSizes ?? fallbackSieveSizes;
  if (Array.isArray(source)) return source.map((item, index) => ({ sieve: String(item?.sieve_size ?? item?.sieve ?? item?.size ?? sieveSizes[index] ?? `Sieve ${index + 1}`), percentage: Number(item?.percentage ?? item?.predicted_percentage ?? item?.value ?? item) })).filter((item) => Number.isFinite(item.percentage));
  if (source && typeof source === 'object') return Object.entries(source).map(([sieve, percentage]) => ({ sieve, percentage: Number(percentage) })).filter((item) => Number.isFinite(item.percentage));
  return [];
}

/** Responsive SVG chart for the predicted cumulative grain-size distribution. */
function GrainSizeChart({ prediction }) {
  const distribution = useMemo(() => distributionFrom(prediction), [prediction]);
  const [hoveredIndex, setHoveredIndex] = useState(null);
  if (!prediction || !distribution.length) return null;

  const width = 720; const height = 330; const margin = { top: 28, right: 30, bottom: 68, left: 52 };
  const chartWidth = width - margin.left - margin.right; const chartHeight = height - margin.top - margin.bottom;
  const points = distribution.map((item, index) => ({ ...item, x: margin.left + (distribution.length === 1 ? chartWidth / 2 : index * (chartWidth / (distribution.length - 1))), y: margin.top + chartHeight - (Math.max(0, Math.min(100, item.percentage)) / 100) * chartHeight }));
  const linePath = points.map((point, index) => `${index ? 'L' : 'M'} ${point.x} ${point.y}`).join(' ');
  const active = hoveredIndex === null ? null : points[hoveredIndex];

  return <motion.section initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25, delay: 0.08 }} className="glass-panel mt-8 rounded-3xl p-5 sm:p-8" aria-labelledby="grain-chart-heading">
    <div><p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Distribution profile</p><h2 id="grain-chart-heading" className="mt-2 text-2xl font-bold tracking-tight text-white">Cumulative grain-size curve</h2><p className="mt-2 text-sm text-slate-400">Predicted percentage passing at each reported sieve size.</p></div>
    <div className="mt-6 overflow-x-auto rounded-2xl border border-white/10 bg-slate-950/45 p-3 shadow-inner sm:p-5"><svg viewBox={`0 0 ${width} ${height}`} className="min-w-[600px] w-full" role="img" aria-label="Line chart of predicted percentage passing by sieve size">
      {[0, 25, 50, 75, 100].map((value) => { const y = margin.top + chartHeight - (value / 100) * chartHeight; return <g key={value}><line x1={margin.left} x2={width - margin.right} y1={y} y2={y} stroke="rgba(148,163,184,.2)" /><text x={margin.left - 10} y={y + 4} fill="#94a3b8" fontSize="11" textAnchor="end">{value}%</text></g>; })}
      <path d={linePath} fill="none" stroke="#67e8f9" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      {points.map((point, index) => <g key={point.sieve} onMouseEnter={() => setHoveredIndex(index)} onMouseLeave={() => setHoveredIndex(null)} onFocus={() => setHoveredIndex(index)} onBlur={() => setHoveredIndex(null)} tabIndex="0" role="graphics-symbol" aria-label={`${point.sieve}: ${point.percentage.toFixed(2)} percent passing`}><circle cx={point.x} cy={point.y} r="9" fill="transparent" /><circle cx={point.x} cy={point.y} r="4" fill="#a5f3fc" stroke="#0f172a" strokeWidth="2" /><text x={point.x} y={height - margin.bottom + 22} fill="#94a3b8" fontSize="11" textAnchor="middle">{point.sieve}</text></g>)}
      {active && <g pointerEvents="none"><rect x={Math.min(active.x + 12, width - 150)} y={Math.max(active.y - 44, 8)} width="138" height="36" rx="7" fill="#0f172a" stroke="rgba(103,232,249,.45)" /><text x={Math.min(active.x + 22, width - 140)} y={Math.max(active.y - 22, 30)} fill="#cffafe" fontSize="11">{active.sieve}: {active.percentage.toFixed(2)}%</text></g>}
      <text x={margin.left} y="16" fill="#a5f3fc" fontSize="12" fontWeight="600">Predicted passing (%)</text>
    </svg></div>
    <p className="mt-4 flex items-center gap-2 text-xs text-slate-400"><span className="inline-block h-0.5 w-6 bg-cyan-300" aria-hidden="true" /> Predicted cumulative distribution. Hover or focus a point for its value.</p>
  </motion.section>;
}

export default GrainSizeChart;
