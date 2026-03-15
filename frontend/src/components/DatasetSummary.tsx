import type { DatasetProfile } from '../api';

interface Props {
  profile: DatasetProfile;
  onReset: () => void;
}

export default function DatasetSummary({ profile, onReset }: Props) {
  return (
    <div className="card dataset-summary">
      <div className="dataset-summary-head">
        <div>
          <span className="section-kicker">Dataset loaded</span>
          <h3>{profile.filename}</h3>
          <p>
            {profile.row_count.toLocaleString()} rows &middot;{' '}
            {profile.column_count} columns &middot; ID: {profile.dataset_id}
          </p>
        </div>
        <button className="btn btn-secondary" onClick={onReset}>
          Upload New File
        </button>
      </div>

      <div className="profile-grid">
        {profile.columns.map((col) => (
          <div key={col.name} className="profile-col">
            <div className="col-name">{col.name}</div>
            <span className="col-type">{col.dtype}</span>
            <div className="stat">
              Nulls: {col.null_count} &middot; Distinct: {col.distinct_count}
            </div>
            {col.dtype === 'numeric' && col.mean != null && (
              <div className="stat">
                Mean: {typeof col.mean === 'number' ? col.mean.toFixed(2) : col.mean}
                {col.min != null && <> &middot; Range: {String(col.min)} to {String(col.max)}</>}
              </div>
            )}
            {col.top_values && col.top_values.length > 0 && (
              <div className="stat">Top: {col.top_values.slice(0, 3).join(', ')}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
