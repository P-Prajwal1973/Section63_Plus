// Risk bands match the placeholder thresholds in predict.py (0.35 / 0.65).
// Update these when the ML side calibrates them.
function getBand(score) {
  if (score < 0.35) return { label: "Low risk", cls: "low" };
  if (score < 0.65) return { label: "Medium risk", cls: "mid" };
  return { label: "High risk", cls: "high" };
}

export default function ScoreCard({ score, model }) {
  const band = getBand(score);
  return (
    <section className="card score-card">
      <h2>AI-generation risk</h2>
      <div className={`score ${band.cls}`}>
        <span className="score-number">{(score * 100).toFixed(0)}%</span>
        <span className="score-label">{band.label}</span>
      </div>
      {model && <p className="muted">Model: {model}</p>}
      <p className="muted score-card-note">
        This score is an indicator, not proof. Accuracy drops on generators the model has not seen.
      </p>
    </section>
  );
}
