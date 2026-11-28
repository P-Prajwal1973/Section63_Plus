export default function CustodyLog({ log }) {
  return (
    <section className="card">
      <h2>4. Chain of custody</h2>
      <p className={log.chainValid ? "badge ok" : "badge bad"}>
        {log.chainValid ? "✓ Chain verified" : "✗ Chain broken: log may have been tampered with"}
      </p>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Time</th>
              <th>Action</th>
              <th>File hash</th>
              <th>Previous hash</th>
            </tr>
          </thead>
          <tbody>
            {log.entries.map((e) => (
              <tr key={e.id}>
                <td>{e.id}</td>
                <td>{new Date(e.timestamp).toLocaleString()}</td>
                <td>{e.action}</td>
                <td className="mono">{e.fileHash}</td>
                <td className="mono">{e.prevHash}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
