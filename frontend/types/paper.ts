export type PaperStatus = "uploaded" | "parsing" | "parsed" | "failed";
export type DocumentType =
  | "draft"
  | "preprint"
  | "manuscript"
  | "article"
  | "report"
  | "thesis"
  | "unknown";
export type MetadataStatus = "complete" | "partial" | "missing" | "conflicting";

export interface Paper {
  id: string;
  filename: string;
  original_filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
  status: PaperStatus;
  document_type: DocumentType;
  page_count: number | null;
  title: string | null;
  authors: string[];
  doi: string | null;
  journal: string | null;
  publication_year: number | null;
  abstract: string | null;
  language: string | null;
  version_label: string | null;
  metadata_status: MetadataStatus;
  metadata_sources: Record<string, unknown>;
  metadata_confidence: Record<string, number>;
  created_at: string;
  updated_at: string;
}

export interface PaperUploadResult {
  paper: Paper;
  duplicate: boolean;
}
