import { motion } from 'framer-motion';
import { HiArrowDownTray, HiCheckCircle } from 'react-icons/hi2';

const fallbackSieveSizes = ['4.75 mm', '2.36 mm', '1.18 mm', '600 µm', '300 µm', '150 µm', '75 µm'];

function unwrapPrediction(prediction) {
  return prediction?.data ?? prediction?.result ?? prediction ?? {};
}

function distributionFrom(prediction) {
  const data = unwrapPrediction(prediction);
  const source = data.grain_size_distribution ?? data.distribution ?? data.predictions ?? data.values;
  const sieveSizes = data.sieve_sizes ?? data.sieves ?? data.sieveSizes ?? fallbackSieveSizes;

  if (Array.isArray(source)) {
    return source.map((item, index) => ({
      sieve: String(item?.sieve_size ?? item?.sieve ?? item?.size ?? sieveSizes[index] ?? `Sieve ${index + 1}`),
      percentage: Number(item?.percentage ?? item?.predicted_percentage ?? item?.value ?? item),
    })).filter(({ percentage }) => Number.isFinite(percentage));
  }
  if (source && typeof source === 'object') {
    return Object.entries(source).map(([sieve, percentage]) => ({ sieve, percentage: Number(percentage) })).filter(({ percentage }) => Number.isFinite(percentage));
  }
  return [];
}

function formatPercentage(value) {
  return `${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}%`;
}

function describeSoil(distribution) {
  if (!distribution.length) return '';
  const finest = distribution[distribution.length - 1]?.percentage ?? 0;
  const passing = distribution.reduce((sum, item) => sum + item.percentage, 0) / distribution.length;
  if (finest >= 50) return 'The predicted profile contains a substantial fine-grained fraction, suggesting soil that may behave more like silt or clay at the smallest sieve sizes.';
  if (passing >= 55) return 'The predicted cumulative distribution is weighted toward material passing the reported sieves, indicating a relatively fine soil profile.';
  return 'The predicted distribution retains a meaningful coarse-grained fraction across the reported sieves, indicating a comparatively granular soil profile.';
}

/** Displays the API prediction in a downloadable, accessible result panel. */
function PredictionResult({ prediction }) {
  const data = unwrapPrediction(prediction);
  const distribution = distributionFrom(prediction);
  const modelName = data.model_name ?? data.modelName ?? data.model?.name;
  const confidence = Number(data.confidence ?? data.confidence_score);
  const timestampValue = data.timestamp ?? data.predicted_at ?? data.created_at;
  const parsedTimestamp = timestampValue ? new Date(timestampValue) : new Date();
  const timestamp = Number.isNaN(parsedTimestamp.getTime()) ? new Date() : parsedTimestamp;

  const downloadCsv = () => {
    const rows = [['Sieve size', 'Predicted percentage'], ...distribution.map(({ sieve, percentage }) => [sieve, percentage])];
    const csv = rows.map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(',')).join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = `soil-grain-prediction-${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  if (!prediction) return null;

  if (!distribution.length) {
    return <section className="mt-8 rounded-3xl border border-white/10 bg-slate-900/60 p-6 text-slate-400 sm:p-8" aria-live="polite">The prediction was received, but it did not include grain-size distribution values to display.</section>;
  }

  return (
    <motion.section initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25 }} className="glass-panel mt-8 rounded-3xl p-5 sm:p-8" aria-labelledby="prediction-result-heading">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="section-kicker flex items-center gap-2"><HiCheckCircle className="size-5" aria-hidden="true" /> Prediction complete</p>
          <h2 id="prediction-result-heading" className="mt-2 text-2xl font-bold tracking-tight text-white">Grain-size results</h2>
          <p className="mt-2 text-sm text-slate-400">Generated {timestamp.toLocaleString()}</p>
        </div>
        <button type="button" onClick={downloadCsv} className="secondary-action w-fit text-cyan-100">
          <HiArrowDownTray className="size-4" aria-hidden="true" /> Download CSV
        </button>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        <div className="surface-card rounded-2xl p-5"><h3 className="text-sm font-semibold text-cyan-100">Prediction summary</h3><p className="mt-2 text-sm leading-6 text-slate-400">{describeSoil(distribution)}</p></div>
        {(modelName || Number.isFinite(confidence)) && <div className="surface-card rounded-2xl p-5"><h3 className="text-sm font-semibold text-cyan-100">Model details</h3>{modelName && <p className="mt-2 text-sm text-slate-400">Model: <span className="font-medium text-slate-200">{modelName}</span></p>}{Number.isFinite(confidence) && <p className="mt-1 text-sm text-slate-400">Confidence: <span className="font-medium text-slate-200">{formatPercentage(confidence <= 1 ? confidence * 100 : confidence)}</span></p>}</div>}
      </div>

      <div className="mt-6 overflow-hidden rounded-2xl border border-white/10 bg-slate-950/25"><div className="overflow-x-auto"><table className="min-w-full text-left text-sm"><caption className="sr-only">Predicted cumulative grain-size distribution by sieve size</caption><thead className="bg-white/[.035] text-xs uppercase tracking-wider text-cyan-100"><tr><th scope="col" className="px-5 py-4 font-semibold">Sieve size</th><th scope="col" className="px-5 py-4 text-right font-semibold">Predicted passing</th></tr></thead><tbody className="divide-y divide-white/[.07]">{distribution.map(({ sieve, percentage }) => <tr key={sieve} className="text-slate-300 transition hover:bg-white/[.025]"><td className="px-5 py-4 font-medium">{sieve}</td><td className="px-5 py-4 text-right tabular-nums font-semibold text-cyan-100">{formatPercentage(percentage)}</td></tr>)}</tbody></table></div></div>
    </motion.section>
  );
}

export default PredictionResult;
