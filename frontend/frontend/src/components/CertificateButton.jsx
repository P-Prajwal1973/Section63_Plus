import { certificateUrl } from "../api";

export default function CertificateButton({ evidenceId }) {
  return (
    <section className="card certificate-card">
      <div>
        <h2>Section 63(4) certificate draft</h2>
        <p className="muted">
          Download the certificate draft with its AI-generation risk annexure.
          Its SHA-256 hash is recorded in the custody log.
        </p>
      </div>
      <a className="button" href={certificateUrl(evidenceId)} target="_blank" rel="noreferrer">
        Download draft certificate (PDF)
      </a>
    </section>
  );
}
