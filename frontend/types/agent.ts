export type FormFillResult = {
  success: boolean;
  fields_filled: string[];
  skipped_fields: string[];
  screenshot_paths: string[];
  model_response_time_ms: number | null;
  message: string | null;
  lead_index?: number;
};

export type LeadRecord = Record<string, string>;

export type ScreenshotFrame = {
  path: string;
  url: string;
  file_name: string;
};

