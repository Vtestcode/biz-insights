import { useCallback, useRef, useState } from 'react';
import { uploadFile } from '../api';
import type { DatasetProfile } from '../api';

interface Props {
  onUpload: (profile: DatasetProfile) => void;
}

export default function FileUpload({ onUpload }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFile = useCallback(
    async (file: File) => {
      setError('');
      setLoading(true);
      try {
        const profile = await uploadFile(file);
        onUpload(profile);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : 'Upload failed');
      } finally {
        setLoading(false);
      }
    },
    [onUpload],
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  return (
    <div className="upload-layout">
      <div className="upload-intro card">
        <span className="section-kicker">Start here</span>
        <h2>Make the workspace yours</h2>
        <p>
          Drop in a CSV or JSON export and the app will profile the dataset, suggest KPIs,
          create charts, and answer follow-up questions.
        </p>
      </div>

      <div
        className={`upload-zone${dragOver ? ' drag-over' : ''}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <div className="icon">+</div>
        <h2>Upload your business data</h2>
        <p>
          Drag & drop a <strong>.csv</strong> or <strong>.json</strong> file
          here, or click to browse.
        </p>
        {loading && (
          <div className="loading-msg upload-loading">
            <span className="spinner" /> Uploading & profiling...
          </div>
        )}
      </div>

      <input
        ref={inputRef}
        type="file"
        accept=".csv,.json"
        hidden
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
      />

      {error && <div className="error-msg upload-error">{error}</div>}
    </div>
  );
}
