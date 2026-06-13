import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDuration(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export const GRADE_THRESHOLDS = { A: 88, B: 75, C: 60 } as const;
export const COLOR_THRESHOLDS = { good: 80, ok: 60 } as const;

export function scoreToColor(score: number): string {
  if (score >= COLOR_THRESHOLDS.good) return "text-emerald-500";
  if (score >= COLOR_THRESHOLDS.ok) return "text-amber-500";
  return "text-red-500";
}

export function scoreToGrade(score: number): string {
  if (score >= GRADE_THRESHOLDS.A) return "A";
  if (score >= GRADE_THRESHOLDS.B) return "B";
  if (score >= GRADE_THRESHOLDS.C) return "C";
  return "D";
}

export function formatMetricValue(value: number): string {
  return value < 1 ? value.toFixed(2) : value.toFixed(1);
}

export function metricInRange(
  value: number,
  min: number | null,
  max: number | null
): boolean {
  if (min === null || max === null) return true;
  return value >= min && value <= max;
}
