export type PaperStatus = "uploaded" | "parsing" | "parsed" | "failed";

export interface Paper {
  id: string;
  filename: string;
  original_filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
  status: PaperStatus;
  page_count: number | null;
  doi: string | null;
  title: string | null;
  journal: string | null;
  year: number | null;
  created_at: string;
  updated_at: string;
}

export interface PaperUploadResult {
  paper: Paper;
  duplicate: boolean;
}
