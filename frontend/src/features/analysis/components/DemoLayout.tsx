"use client";

import { ScoreBreakdown } from "./ScoreBreakdown";
import { MetricsCards } from "./MetricsCards";
import { MetricsRadarChart } from "./MetricsRadarChart";
import { Recommendations } from "./Recommendations";
import type { Metric, Recommendation } from "@/types";

export interface DemoData {
  score: number;
  shootingArm: string;
  framesAnalyzed: number;
  processingTime: number;
  date: string;
  poseImage: string;
  metrics: Metric[];
  recommendations: Recommendation[];
}

export function DemoLayout({ data }: { data: DemoData }) {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-4xl mx-auto px-4 py-8 space-y-6 animate-fade-in">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold">Shot Analysis Report</h1>
            <p className="text-xs text-muted-foreground">{data.date}</p>
          </div>
          <span className="text-xs bg-primary/10 text-primary border border-primary/20 rounded-full px-3 py-1 font-medium flex-shrink-0">
            Demo
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="lg:col-span-1">
            <ScoreBreakdown
              score={data.score}
              shootingArm={data.shootingArm}
              framesAnalyzed={data.framesAnalyzed}
              processingTime={data.processingTime}
            />
          </div>
          <div className="lg:col-span-2">
            <MetricsRadarChart metrics={data.metrics} />
          </div>
        </div>

        <div className="bg-card border border-border rounded-xl p-6 space-y-3">
          <div>
            <h3 className="font-semibold">Pose Visualization</h3>
            <p className="text-sm text-muted-foreground mt-0.5">
              MediaPipe skeleton overlay: Loading → Release
            </p>
          </div>
          <img
            src={`${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}${data.poseImage}`}
            alt="Pose skeleton overlay"
            className="w-full rounded-lg object-contain bg-black max-h-[480px]"
          />
        </div>

        <div className="space-y-2">
          <h2 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider">
            Metrics Detail
          </h2>
          <MetricsCards metrics={data.metrics} />
        </div>

        <Recommendations recommendations={data.recommendations} />

        <p className="text-xs text-muted-foreground text-center pb-4">
          Built with MediaPipe Pose · FastAPI · Next.js
        </p>
      </div>
    </div>
  );
}
