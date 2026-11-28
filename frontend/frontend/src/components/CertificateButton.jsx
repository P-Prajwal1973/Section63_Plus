import { certificateUrl } from "../api";

export default function CertificateButton({ evidenceId }) {
  return (
    <section className="card">
      <h2>5. Certificate</h2>
      <p className="muted">
        Download the draft Section 63(4) certificate with the AI-Generation Risk Annexure.
      </p>
      <a className="button" href={certificateUrl(evidenceId)} target="_blank" rel="noreferrer">
        Download draft certificate (PDF)
      </a>
    </section>
  );
}
