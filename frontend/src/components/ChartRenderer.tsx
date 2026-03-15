import {
  BarChart, Bar,
  LineChart, Line,
  PieChart, Pie, Cell,
  ScatterChart, Scatter,
  AreaChart, Area,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer,
} from 'recharts';
import type { ChartSpec } from '../api';

const COLORS = [
  '#6366f1', '#22c55e', '#f59e0b', '#ef4444', '#06b6d4',
  '#ec4899', '#8b5cf6', '#14b8a6', '#f97316', '#64748b',
];

interface Props {
  spec: ChartSpec;
  data: Record<string, unknown>[];
}

/**
 * Aggregate raw rows according to the chart spec (groupby x, agg y).
 */
function aggregateData(
  data: Record<string, unknown>[],
  x: string,
  y: string,
  agg: string,
): Record<string, unknown>[] {
  const groups: Record<string, number[]> = {};
  for (const row of data) {
    const key = String(row[x] ?? 'N/A');
    const val = Number(row[y]);
    if (isNaN(val)) continue;
    if (!groups[key]) groups[key] = [];
    groups[key].push(val);
  }

  return Object.entries(groups).map(([key, vals]) => {
    let value: number;
    switch (agg) {
      case 'mean':
        value = vals.reduce((a, b) => a + b, 0) / vals.length;
        break;
      case 'count':
        value = vals.length;
        break;
      case 'min':
        value = Math.min(...vals);
        break;
      case 'max':
        value = Math.max(...vals);
        break;
      case 'median': {
        const sorted = [...vals].sort((a, b) => a - b);
        const mid = Math.floor(sorted.length / 2);
        value = sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
        break;
      }
      default: // sum
        value = vals.reduce((a, b) => a + b, 0);
    }
    return { [x]: key, [y]: Math.round(value * 100) / 100 };
  });
}

export default function ChartRenderer({ spec, data }: Props) {
  if (!data.length) return <p style={{ color: 'var(--text-dim)' }}>No data to chart.</p>;

  const chartData = aggregateData(data, spec.x, spec.y, spec.aggregation);
  if (!chartData.length) return <p style={{ color: 'var(--text-dim)' }}>Could not aggregate data for this chart.</p>;

  const common = {
    data: chartData,
    margin: { top: 10, right: 20, bottom: 5, left: 10 },
  };

  const renderChart = () => {
    switch (spec.chart_type) {
      case 'line':
        return (
          <LineChart {...common}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey={spec.x} stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <YAxis stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text)' }} />
            <Legend />
            <Line type="monotone" dataKey={spec.y} stroke={COLORS[0]} strokeWidth={2} dot={{ r: 4 }} />
          </LineChart>
        );

      case 'pie':
        return (
          <PieChart>
            <Pie
              data={chartData}
              dataKey={spec.y}
              nameKey={spec.x}
              cx="50%"
              cy="50%"
              outerRadius={100}
              label={({ name }) => name}
            >
              {chartData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text)' }} />
            <Legend />
          </PieChart>
        );

      case 'scatter':
        return (
          <ScatterChart {...common}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey={spec.x} stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <YAxis dataKey={spec.y} stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text)' }} />
            <Scatter data={chartData} fill={COLORS[0]} />
          </ScatterChart>
        );

      case 'area':
        return (
          <AreaChart {...common}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey={spec.x} stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <YAxis stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text)' }} />
            <Area type="monotone" dataKey={spec.y} stroke={COLORS[0]} fill={COLORS[0]} fillOpacity={0.2} />
          </AreaChart>
        );

      default: // bar, histogram
        return (
          <BarChart {...common}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey={spec.x} stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <YAxis stroke="var(--text-dim)" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text)' }} />
            <Legend />
            <Bar dataKey={spec.y} fill={COLORS[0]} radius={[4, 4, 0, 0]} />
          </BarChart>
        );
    }
  };

  return (
    <ResponsiveContainer width="100%" height={320}>
      {renderChart()}
    </ResponsiveContainer>
  );
}
