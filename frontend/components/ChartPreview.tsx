"use client";

import { useEffect, useRef, useState } from "react";

import { saveAs } from "file-saver";
import { toPng, toSvg } from "html-to-image";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Label,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

interface ChartPreviewProps {
  data: Record<string, unknown>[];
  xColumn: string;
  yColumns: string[];
  chartType: string;
  chartTitle: string;
}

type ExportFormat = "png" | "svg";

const COLOR_PALETTE = [
  "#2563eb",
  "#dc2626",
  "#16a34a",
  "#9333ea",
  "#ea580c",
  "#0891b2",
  "#ca8a04",
  "#db2777",
  "#4f46e5",
  "#475569",
  "#000000",
];

function parseNumericValue(value: unknown): number | null {
  if (typeof value === "number") {
    return Number.isFinite(value) ? value : null;
  }

  if (typeof value !== "string") {
    return null;
  }

  const cleaned = value
    .trim()
    .replace(/\s/g, "")
    .replace(/%$/, "")
    .replace(/\.(?=\d{3}(?:\D|$))/g, "")
    .replace(",", ".");

  if (cleaned === "") {
    return null;
  }

  const number = Number(cleaned);

  return Number.isFinite(number) ? number : null;
}

function createFileName(title: string, extension: ExportFormat): string {
  const normalizedTitle = title
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");

  const baseName = normalizedTitle || "paperchart";

  return `${baseName}.${extension}`;
}

async function dataUrlToBlob(dataUrl: string): Promise<Blob> {
  const response = await fetch(dataUrl);

  if (!response.ok) {
    throw new Error("No se pudo preparar el archivo para descargar.");
  }

  return response.blob();
}

export default function ChartPreview({
  data,
  xColumn,
  yColumns,
  chartType,
  chartTitle,
}: ChartPreviewProps) {
  const exportAreaRef = useRef<HTMLDivElement>(null);

  const [seriesColors, setSeriesColors] = useState<Record<string, string>>({});
  const [exporting, setExporting] = useState<ExportFormat | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);

  useEffect(() => {
    setSeriesColors((currentColors) => {
      const nextColors: Record<string, string> = {};

      yColumns.forEach((column, index) => {
        nextColors[column] =
          currentColors[column] ??
          COLOR_PALETTE[index % COLOR_PALETTE.length];
      });

      return nextColors;
    });
  }, [yColumns]);

  if (!xColumn || yColumns.length === 0) {
    return null;
  }

  const chartData = data
    .map((row) => {
      const convertedRow: Record<string, unknown> = {
        ...row,
        [xColumn]: String(row[xColumn] ?? ""),
      };

      yColumns.forEach((column) => {
        convertedRow[column] = parseNumericValue(row[column]);
      });

      return convertedRow;
    })
    .filter((row) => {
      const hasValidX = row[xColumn] !== "";

      const hasAtLeastOneValidY = yColumns.some(
        (column) => typeof row[column] === "number",
      );

      return hasValidX && hasAtLeastOneValidY;
    });

  const scatterData = data
    .map((row) => {
      const convertedRow: Record<string, number | null> = {
        [xColumn]: parseNumericValue(row[xColumn]),
      };

      yColumns.forEach((column) => {
        convertedRow[column] = parseNumericValue(row[column]);
      });

      return convertedRow;
    })
    .filter((row) => {
      const hasValidX = typeof row[xColumn] === "number";

      const hasAtLeastOneValidY = yColumns.some(
        (column) => typeof row[column] === "number",
      );

      return hasValidX && hasAtLeastOneValidY;
    });

  if (chartType === "scatter" && scatterData.length === 0) {
    return (
      <p style={{ marginTop: "2rem" }}>
        Para una gráfica de dispersión, la columna X y al menos una columna Y
        deben contener valores numéricos.
      </p>
    );
  }

  if (chartType !== "scatter" && chartData.length === 0) {
    return (
      <p style={{ marginTop: "2rem" }}>
        No hay valores numéricos válidos en las columnas Y seleccionadas.
      </p>
    );
  }

  function changeSeriesColor(column: string, color: string) {
    setSeriesColors((currentColors) => ({
      ...currentColors,
      [column]: color,
    }));
  }

  async function exportChart(format: ExportFormat) {
    const exportArea = exportAreaRef.current;

    if (!exportArea || exporting !== null) {
      return;
    }

    setExporting(format);
    setExportError(null);

    try {
      const options = {
        backgroundColor: "#ffffff",
        cacheBust: true,
      };

      const dataUrl =
        format === "png"
          ? await toPng(exportArea, {
              ...options,
              pixelRatio: 2,
            })
          : await toSvg(exportArea, options);

      const blob = await dataUrlToBlob(dataUrl);

      saveAs(blob, createFileName(chartTitle, format));
    } catch (error) {
      console.error(error);

      setExportError(
        error instanceof Error
          ? error.message
          : "No se pudo exportar la gráfica.",
      );
    } finally {
      setExporting(null);
    }
  }

  function renderYAxis() {
    return (
      <YAxis>
        <Label
          value={yColumns.join(", ")}
          angle={-90}
          position="insideLeft"
          style={{ textAnchor: "middle" }}
        />
      </YAxis>
    );
  }

  function renderCategoricalXAxis() {
    return (
      <XAxis
        dataKey={xColumn}
        interval={0}
        angle={-25}
        textAnchor="end"
        height={110}
      >
        <Label
          value={xColumn}
          position="insideBottom"
          offset={-5}
          style={{ textAnchor: "middle" }}
        />
      </XAxis>
    );
  }

  function renderScatterXAxis() {
    return (
      <XAxis type="number" dataKey={xColumn} name={xColumn}>
        <Label
          value={xColumn}
          position="insideBottom"
          offset={-5}
          style={{ textAnchor: "middle" }}
        />
      </XAxis>
    );
  }

  const representedRows =
    chartType === "scatter" ? scatterData.length : chartData.length;

  return (
    <div style={{ width: "100%", marginTop: "2rem" }}>
      <p
        style={{
          marginBottom: "1rem",
          fontWeight: 500,
        }}
      >
        Filas representadas: {representedRows} de {data.length}
      </p>

      <div
        style={{
          marginBottom: "1.5rem",
          padding: "1rem",
          border: "1px solid #d1d5db",
          borderRadius: "8px",
        }}
      >
        <strong>Colores de las series</strong>

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "0.75rem",
            marginTop: "1rem",
          }}
        >
          {yColumns.map((column) => (
            <div
              key={column}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "0.75rem",
                flexWrap: "wrap",
              }}
            >
              <span
                style={{
                  minWidth: "150px",
                  fontWeight: 500,
                }}
              >
                {column}
              </span>

              {COLOR_PALETTE.map((color) => {
                const isSelected = seriesColors[column] === color;

                return (
                  <button
                    key={color}
                    type="button"
                    title={`Usar ${color} para ${column}`}
                    aria-label={`Usar color ${color} para ${column}`}
                    onClick={() => changeSeriesColor(column, color)}
                    style={{
                      width: "28px",
                      height: "28px",
                      padding: 0,
                      borderRadius: "50%",
                      border: isSelected
                        ? "3px solid #111827"
                        : "1px solid #9ca3af",
                      backgroundColor: color,
                      cursor: "pointer",
                    }}
                  />
                );
              })}
            </div>
          ))}
        </div>
      </div>

      <div
        style={{
          display: "flex",
          gap: "0.75rem",
          alignItems: "center",
          flexWrap: "wrap",
          marginBottom: "1rem",
        }}
      >
        <button
          type="button"
          onClick={() => void exportChart("svg")}
          disabled={exporting !== null}
          style={{
            padding: "0.6rem 1rem",
            border: "1px solid #9ca3af",
            borderRadius: "6px",
            backgroundColor: "#ffffff",
            cursor: exporting !== null ? "not-allowed" : "pointer",
            fontWeight: 600,
          }}
        >
          {exporting === "svg" ? "Exportando SVG..." : "Exportar SVG"}
        </button>

        <button
          type="button"
          onClick={() => void exportChart("png")}
          disabled={exporting !== null}
          style={{
            padding: "0.6rem 1rem",
            border: "1px solid #111827",
            borderRadius: "6px",
            backgroundColor: "#111827",
            color: "#ffffff",
            cursor: exporting !== null ? "not-allowed" : "pointer",
            fontWeight: 600,
          }}
        >
          {exporting === "png" ? "Exportando PNG..." : "Exportar PNG"}
        </button>
      </div>

      {exportError && (
        <p
          role="alert"
          style={{
            marginBottom: "1rem",
            color: "#b91c1c",
          }}
        >
          {exportError}
        </p>
      )}

      <div
        ref={exportAreaRef}
        style={{
          width: "100%",
          padding: "20px",
          backgroundColor: "#ffffff",
          boxSizing: "border-box",
        }}
      >
        {chartTitle.trim() !== "" && (
          <h2
            style={{
              textAlign: "center",
              marginTop: 0,
              marginBottom: "1rem",
              color: "#111827",
            }}
          >
            {chartTitle}
          </h2>
        )}

        <div style={{ width: "100%", height: 500 }}>
          <ResponsiveContainer width="100%" height="100%">
            {chartType === "line" ? (
              <LineChart
                data={chartData}
                margin={{
                  top: 10,
                  right: 30,
                  left: 20,
                  bottom: 10,
                }}
              >
                <CartesianGrid strokeDasharray="3 3" />

                {renderCategoricalXAxis()}
                {renderYAxis()}

                <Tooltip />

                <Legend verticalAlign="top" align="center" height={40} />

                {yColumns.map((column) => (
                  <Line
                    key={column}
                    type="monotone"
                    dataKey={column}
                    name={column}
                    stroke={seriesColors[column]}
                    fill={seriesColors[column]}
                    strokeWidth={2}
                    dot={{
                      fill: seriesColors[column],
                      stroke: seriesColors[column],
                    }}
                    activeDot={{
                      fill: seriesColors[column],
                      stroke: seriesColors[column],
                    }}
                    connectNulls
                  />
                ))}
              </LineChart>
            ) : chartType === "scatter" ? (
              <ScatterChart
                margin={{
                  top: 10,
                  right: 30,
                  left: 20,
                  bottom: 10,
                }}
              >
                <CartesianGrid strokeDasharray="3 3" />

                {renderScatterXAxis()}
                {renderYAxis()}

                <Tooltip cursor={{ strokeDasharray: "3 3" }} />

                <Legend verticalAlign="top" align="center" height={40} />

                {yColumns.map((column) => (
                  <Scatter
                    key={column}
                    name={column}
                    data={scatterData}
                    dataKey={column}
                    fill={seriesColors[column]}
                  />
                ))}
              </ScatterChart>
            ) : (
              <BarChart
                data={chartData}
                margin={{
                  top: 10,
                  right: 30,
                  left: 20,
                  bottom: 10,
                }}
              >
                <CartesianGrid strokeDasharray="3 3" />

                {renderCategoricalXAxis()}
                {renderYAxis()}

                <Tooltip />

                <Legend verticalAlign="top" align="center" height={40} />

                {yColumns.map((column) => (
                  <Bar
                    key={column}
                    dataKey={column}
                    name={column}
                    fill={seriesColors[column]}
                  />
                ))}
              </BarChart>
            )}
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
