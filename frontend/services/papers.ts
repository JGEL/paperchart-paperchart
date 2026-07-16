import type { Paper, PaperUploadResult } from "../types/paper";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface UploadOptions {
  onProgress?: (percentage: number) => void;
}

interface ApiErrorBody {
  detail?: string;
}

export function uploadPaper(
  file: File,
  options: UploadOptions = {},
): Promise<PaperUploadResult> {
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    const formData = new FormData();
    formData.append("file", file);

    request.open("POST", `${apiUrl}/api/v1/papers`);
    request.responseType = "json";

    request.upload.addEventListener("progress", (event) => {
      if (!event.lengthComputable) {
        return;
      }

      options.onProgress?.(Math.round((event.loaded / event.total) * 100));
    });

    request.addEventListener("load", () => {
      if (request.status === 200 || request.status === 201) {
        resolve({
          paper: request.response as Paper,
          duplicate: request.status === 200,
        });
        return;
      }

      const body = request.response as ApiErrorBody | null;
      reject(
        new Error(
          body?.detail ?? `Upload failed with status ${request.status}.`,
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
