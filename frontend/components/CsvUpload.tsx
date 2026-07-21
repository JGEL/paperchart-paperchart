"use client";

import ChartPreview from "./ChartPreview";

import { ChangeEvent, useRef, useState } from "react";

import { previewCsv, type CsvPreview } from "../services/csv";

export default function CsvUpload() {
  const inputRef = useRef<HTMLInputElement>(null);

  const [preview, setPreview] = useState<CsvPreview | null>(null);
  const [xColumn, setXColumn] = useState("");
  const [yColumns, setYColumns] = useState<string[]>([]);
  const [chartType, setChartType] = useState("bar");
  const [chartTitle, setChartTitle] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  async function handleFile(file: File) {
    setUploading(true);
    setError(null);
    setPreview(null);

    try {
      const result = await previewCsv(file);
      setPreview(result);
      if (result.columns.length > 0) {
      setXColumn(result.columns[0]);
    }

    if (result.columns.length > 1) {
      setYColumns([result.columns[1]]);
    }

    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setUploading(false);
    }
  }

  function onChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];

    if (file) {
      void handleFile(file);
    }
  }

  return (
    <section className="upload-panel">
      <h2>Upload CSV</h2>

      <input
        ref={inputRef}
        type="file"
        accept=".csv,text/csv"
        onChange={onChange}
        disabled={uploading}
      />

      {uploading && <p>Reading CSV...</p>}

      {error && <p>{error}</p>}

      {preview && (
  <div>
    <p>
      <strong>File:</strong> {preview.filename}
    </p>

    <p>
      <strong>Rows:</strong> {preview.rows}
    </p>

    <p>
      <strong>Columns:</strong> {preview.columns.join(", ")}
    </p>

<div style={{ margin: "1rem 0" }}>
  <label>
    X:&nbsp;
    <select
      value={xColumn}
      onChange={(e) => setXColumn(e.target.value)}
    >
      {preview.columns.map((column) => (
        <option key={column} value={column}>
          {column}
        </option>
      ))}
    </select>
  </label>

  <span style={{ marginLeft: "2rem" }} />

  <label>
  Y:&nbsp;
  <select
    multiple
    size={Math.min(8, preview.columns.length)}
    value={yColumns}
    onChange={(e) => {
      const values = Array.from(
        e.target.selectedOptions,
        (option) => option.value
      );

      setYColumns(values);
    }}
    style={{
      minWidth: "220px",
      verticalAlign: "top",
    }}
  >
    {preview.columns.map((column) => (
      <option key={column} value={column}>
        {column}
      </option>
    ))}
  </select>
</label>
</div>

<div style={{ marginBottom: "1rem" }}>
  <label>
    Tipo de gráfico:&nbsp;

    <select
      value={chartType}
      onChange={(e) => setChartType(e.target.value)}
    >
      <option value="bar">Barras</option>
      <option value="line">Líneas</option>
      <option value="scatter">Dispersión</option>
    </select>
  </label>
</div>

<div style={{ marginBottom: "1rem" }}>
  <label>
    Título:&nbsp;

    <input
      type="text"
      value={chartTitle}
      onChange={(e) => setChartTitle(e.target.value)}
      placeholder="Escriba un título para la gráfica"
      style={{ width: "400px" }}
    />
  </label>
</div>

    <table>
      <thead>
        <tr>
          {preview.columns.map((column) => (
            <th key={column}>{column}</th>
          ))}
        </tr>
      </thead>

      <tbody>
        {preview.preview.map((row, index) => (
          <tr key={index}>
            {preview.columns.map((column) => (
              <td key={column}>
                {String(row[column] ?? "")}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>

<ChartPreview
  data={preview.data}
  xColumn={xColumn}
  yColumns={yColumns}
  chartType={chartType}
  chartTitle={chartTitle}
/>

  </div>
)}
</section>
  );
}
