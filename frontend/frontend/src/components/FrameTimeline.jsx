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

export default function FrameTimeline({ frameScores }) {
  const data = frameScores.map((score, i) => ({ frame: i + 1, score }));

  return (
    <section className="card">
      <h2>3. Per-frame timeline</h2>
      <p className="muted">Higher means that part of the video looks more AI-generated.</p>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="frame" label={{ value: "Sampled frame", position: "insideBottom", offset: -5 }} />
            <YAxis domain={[0, 1]} />
            <Tooltip />
            <ReferenceLine y={0.65} stroke="#c0392b" strokeDasharray="4 4" />
            <ReferenceLine y={0.35} stroke="#e0a800" strokeDasharray="4 4" />
            <Line type="monotone" dataKey="score" stroke="#2f6fed" strokeWidth={2} dot />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
