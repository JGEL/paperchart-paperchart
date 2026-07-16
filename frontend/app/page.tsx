import PaperUpload from "../components/PaperUpload";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function Home() {
  return (
    <main>
      <section className="hero">
        <p className="eyebrow">Open-source scientific visualization</p>
        <h1>Turn paper results into reproducible charts.</h1>
        <p className="lead">
          PaperChart extracts, validates, and visualizes scientific results
          while preserving a traceable link to their source.
        </p>
        <div className="actions">
          <a className="primary" href="#upload-title">
            Upload a paper
          </a>
          <a className="secondary" href={`${apiUrl}/docs`}>
            Open API docs
          </a>
        </div>
      </section>

      <PaperUpload />

      <section className="grid" aria-label="Project principles">
        <article>
          <h2>Traceable</h2>
          <p>
            Every value should point back to its page, table, or source passage.
          </p>
        </article>
        <article>
          <h2>Reproducible</h2>
          <p>
            Data transformations and chart settings remain exportable and
            inspectable.
          </p>
        </article>
        <article>
          <h2>Provider-neutral</h2>
          <p>AI extraction will support multiple providers and local models.</p>
        </article>
      </section>
    </main>
  );
}
