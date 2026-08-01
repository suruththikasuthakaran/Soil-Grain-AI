/** Download a saved grain-size distribution using the existing CSV schema. */
export function downloadPredictionCsv(distribution, predictionId) {
  const rows = [['Sieve size', 'Predicted percentage'], ...distribution.map(({ sieve_size: sieve, percentage }) => [sieve, percentage])];
  const csv = rows.map((row) => row.map((value) => `"${String(value).replaceAll('"', '""')}"`).join(',')).join('\n');
  const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `soil-grain-prediction-${predictionId}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}
