import { lazy, Suspense, useEffect, useState } from 'react';
import { getInsights } from '../api';
import type { DatasetProfile, InsightsResponse } from '../api';

const ChartRenderer = lazy(() => import('./ChartRenderer'));

interface Props {
  datasetId: string;
  profile: DatasetProfile;
  insights: InsightsResponse | null;
  onInsightsLoaded: (data: InsightsResponse) => void;
}

export default function DashboardView({ datasetId, profile, insights, onInsightsLoaded }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (insights) return;
    let cancelled = false;
    setLoading(true);
    setError('');
    getInsights(datasetId)
      .then((data) => {
        if (!cancelled) onInsightsLoaded(data);
      })
      .catch((e) => {
        if (!cancelled) setError(e.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [datasetId]);

  if (loading) {
    return (
      <div className="loading-msg">
        <span className="spinner" /> Generating dashboard charts...
      </div>
    );
  }

  if (error) return <div className="error-msg">{error}</div>;

  const charts = insights?.suggested_charts ?? [];

  if (!charts.length) {
    return (
      <div className="card">
        <p>No charts suggested yet. Generate insights first from the Insights tab.</p>
      </div>
    );
  }

  return (
    <div className="section-stack">
      <div className="section-heading">
        <span className="section-kicker">Visuals</span>
        <h3>Auto-Generated Dashboard ({charts.length} charts)</h3>
      </div>
      {charts.map((spec, i) => (
        <div key={i} className="chart-card">
          <h4>{spec.title || `${spec.chart_type} - ${spec.y} by ${spec.x}`}</h4>
          {spec.description && <div className="chart-desc">{spec.description}</div>}
          <Suspense
            fallback={
              <div className="loading-msg">
                <span className="spinner" /> Loading chart...
              </div>
            }
          >
            <ChartRenderer spec={spec} data={profile.sample_rows} />
          </Suspense>
        </div>
      ))}
    </div>
  );
}
