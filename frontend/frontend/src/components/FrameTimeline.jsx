import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
} from "recharts";

export default function FrameTimeline({ windowScores }) {
  const data = windowScores.map((window, i) => ({
    window: i + 1,
    startSeconds: window.startSeconds,
    endSeconds: window.endSeconds,
    score: window.score,
  }));

  return (
    <section className="card">
      <h2>Video-window signals</h2>
      <p className="muted">Each point scores a sampled video window; higher means it looks more AI-generated.</p>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="window" label={{ value: "Video window", position: "insideBottom", offset: -5 }} />
            <YAxis domain={[0, 1]} />
            <Tooltip
              labelFormatter={(window, payload) => {
                const point = payload?.[0]?.payload;
                return point
                  ? `Window ${window} (${point.startSeconds.toFixed(1)}–${point.endSeconds.toFixed(1)} s)`
                  : `Window ${window}`;
              }}
            />
            <ReferenceLine y={0.65} stroke="#c0392b" strokeDasharray="4 4" />
            <ReferenceLine y={0.35} stroke="#e0a800" strokeDasharray="4 4" />
            <Line type="monotone" dataKey="score" stroke="#2f6fed" strokeWidth={2} dot />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
