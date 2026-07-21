const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface CsvPreview {
  filename: string;
  rows: number;
  columns: string[];
  preview: Record<string, unknown>[];
  data: Record<string, unknown>[];
}

interface UploadOptions {
  onProgress?: (percentage: number) => void;
}

interface ApiErrorBody {
  detail?: string;
}

export function previewCsv(
  file: File,
  options: UploadOptions = {},
): Promise<CsvPreview> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();

    const formData = new FormData();
    formData.append("file", file);

    request.open("POST", `${apiUrl}/api/v1/csv/preview`);
    request.responseType = "json";

    request.upload.addEventListener("progress", (event) => {
      if (!event.lengthComputable) {
        return;
      }

      options.onProgress?.(
        Math.round((event.loaded / event.total) * 100),
      );
    });

    request.addEventListener("load", () => {
      if (request.status === 200) {
        resolve(request.response as CsvPreview);
        return;
      }

      const body = request.response as ApiErrorBody | null;

      reject(
        new Error(
          body?.detail ??
            `Upload failed with status ${request.status}.`,
        ),
      );
    });

    request.addEventListener("error", () => {
      reject(
        new Error(
          "The API could not be reached. Check that Docker is running.",
        ),
      );
    });

    request.addEventListener("abort", () => {
      reject(new Error("The upload was cancelled."));
    });

    request.send(formData);
  });
}
