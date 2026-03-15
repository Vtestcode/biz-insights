import { lazy, Suspense, useState, useRef, useEffect } from 'react';
import { queryDataset } from '../api';
import type { QueryResponse } from '../api';

const ChartRenderer = lazy(() => import('./ChartRenderer'));

interface Message {
  role: 'user' | 'assistant';
  text: string;
  response?: QueryResponse;
}

interface Props {
  datasetId: string;
}

export default function QueryChat({ datasetId }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    const q = input.trim();
    if (!q || loading) return;

    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setInput('');
    setLoading(true);

    try {
      const res = await queryDataset(datasetId, q);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: res.answer, response: res },
      ]);
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Query failed';
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: `Error: ${msg}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty-state">
            Ask a question about your data - for example:
            <br />
            <em>"What are the top 5 products by revenue?"</em>
            <br />
            <em>"Show the trend of sales over time"</em>
            <br />
            <em>"Which category has the highest average order value?"</em>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i}>
            <div className={`chat-bubble ${msg.role}`}>{msg.text}</div>

            {msg.response?.result_table && msg.response.result_table.length > 0 && (
              <div className="table-wrap chat-result-table">
                <table>
                  <thead>
                    <tr>
                      {Object.keys(msg.response.result_table[0]).map((col) => (
                        <th key={col}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {msg.response.result_table.slice(0, 20).map((row, ri) => (
                      <tr key={ri}>
                        {Object.values(row).map((val, ci) => (
                          <td key={ci}>{val != null ? String(val) : '-'}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {msg.response?.chart && msg.response.result_table.length > 0 && (
              <div className="chart-card chat-result-chart">
                <h4>{msg.response.chart.title || 'Chart'}</h4>
                <Suspense
                  fallback={
                    <div className="loading-msg">
                      <span className="spinner" /> Loading chart...
                    </div>
                  }
                >
                  <ChartRenderer
                    spec={msg.response.chart}
                    data={msg.response.result_table}
                  />
                </Suspense>
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="loading-msg">
            <span className="spinner" /> Thinking...
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          placeholder="Ask a question about your data..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          disabled={loading}
        />
        <button className="btn" onClick={handleSend} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>
    </div>
  );
}
