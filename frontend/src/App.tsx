import { useState } from 'react';
import type { DatasetProfile, InsightsResponse } from './api';
import FileUpload from './components/FileUpload';
import DatasetSummary from './components/DatasetSummary';
import InsightsView from './components/InsightsView';
import DashboardView from './components/DashboardView';
import QueryChat from './components/QueryChat';

type Tab = 'insights' | 'dashboard' | 'ask';

export default function App() {
  const [profile, setProfile] = useState<DatasetProfile | null>(null);
  const [insights, setInsights] = useState<InsightsResponse | null>(null);
  const [tab, setTab] = useState<Tab>('insights');

  const handleUpload = (p: DatasetProfile) => {
    setProfile(p);
    setInsights(null);
    setTab('insights');
  };

  const handleReset = () => {
    setProfile(null);
    setInsights(null);
    setTab('insights');
  };

  return (
    <div className="app-shell">
      <div className="background-orb orb-1" />
      <div className="background-orb orb-2" />
      <div className="background-grid" />

      <div className="app-container">
        <header className="hero">
          <div className="hero-copy">
            <div className="eyebrow">Business intelligence workspace</div>
            <div className="brand-row">
              <div className="logo">B</div>
              <div>
                <h1>BizInsights</h1>
                <div className="subtitle">
                  Upload a dataset, uncover patterns, and turn raw rows into clear business decisions.
                </div>
              </div>
            </div>
          </div>

          <div className="hero-metrics">
            <div className="metric-pill">
              <span className="metric-label">Mode</span>
              <strong>{profile ? 'Analysis Ready' : 'Waiting for Data'}</strong>
            </div>
            <div className="metric-pill">
              <span className="metric-label">Views</span>
              <strong>{profile ? 'Insights, Dashboard, Ask' : 'Upload'}</strong>
            </div>
          </div>
        </header>

        {!profile ? (
          <FileUpload onUpload={handleUpload} />
        ) : (
          <div className="content-shell">
            <DatasetSummary profile={profile} onReset={handleReset} />

            <div className="tabs">
              <button
                className={tab === 'insights' ? 'active' : ''}
                onClick={() => setTab('insights')}
              >
                Insights
              </button>
              <button
                className={tab === 'dashboard' ? 'active' : ''}
                onClick={() => setTab('dashboard')}
              >
                Dashboard
              </button>
              <button
                className={tab === 'ask' ? 'active' : ''}
                onClick={() => setTab('ask')}
              >
                Ask
              </button>
            </div>

            {tab === 'insights' && (
              <InsightsView
                datasetId={profile.dataset_id}
                insights={insights}
                onInsightsLoaded={setInsights}
              />
            )}
            {tab === 'dashboard' && (
              <DashboardView
                datasetId={profile.dataset_id}
                profile={profile}
                insights={insights}
                onInsightsLoaded={setInsights}
              />
            )}
            {tab === 'ask' && <QueryChat datasetId={profile.dataset_id} />}
          </div>
        )}
      </div>
    </div>
  );
}
