import { useEffect, useState } from 'react';
import { getInsights } from '../api';
import type { InsightsResponse } from '../api';

interface Props {
  datasetId: string;
  insights: InsightsResponse | null;
  onInsightsLoaded: (data: InsightsResponse) => void;
}

export default function InsightsView({ datasetId, insights, onInsightsLoaded }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (insights) return;
    let cancelled = false;
    setLoading(true);
    setError('');
    getInsights(datasetId)
      .then((data) => {
        if (!cancelled) {
          onInsightsLoaded(data);
        }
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
        <span className="spinner" /> Generating AI insights... this may take a moment.
      </div>
    );
  }

  if (error) return <div className="error-msg">{error}</div>;
  if (!insights) return null;

  return (
    <div className="section-stack">
      {insights.kpis.length > 0 && (
        <section className="section-stack">
          <div className="section-heading">
            <span className="section-kicker">Metrics</span>
            <h3>Suggested KPIs</h3>
          </div>
          <div className="kpi-grid">
            {insights.kpis.map((kpi, i) => (
              <div key={i} className="kpi-card">
                <div className="kpi-name">{kpi.name}</div>
                {kpi.formula && <div className="kpi-formula">{kpi.formula}</div>}
                {kpi.description && <div className="kpi-desc">{kpi.description}</div>}
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="section-stack">
        <div className="section-heading">
          <span className="section-kicker">Findings</span>
          <h3>Key Insights</h3>
        </div>
        {insights.insights.map((item, i) => (
          <div key={i} className="card">
            <h3>{item.title}</h3>
            <p>{item.description}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
