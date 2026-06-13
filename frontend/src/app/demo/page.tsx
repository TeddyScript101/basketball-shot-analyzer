"use client";

import { DemoLayout } from "@/features/analysis/components/DemoLayout";
import type { DemoData } from "@/features/analysis/components/DemoLayout";

const DEMO: DemoData = {
  score: 76.3,
  shootingArm: "right",
  framesAnalyzed: 207,
  processingTime: 28.58,
  date: "June 13, 2026 at 12:03 PM",
  poseImage: "/demo-pose.jpg",
  metrics: [
    { id: 91, metric_name: "Release Angle",         metric_value: 67.4,  metric_unit: "degrees",    ideal_min: 45,   ideal_max: 55   },
    { id: 92, metric_name: "Elbow Angle at Release", metric_value: 179.7, metric_unit: "degrees",    ideal_min: 155,  ideal_max: 175  },
    { id: 93, metric_name: "Knee Bend at Setup",     metric_value: 116.6, metric_unit: "degrees",    ideal_min: 70,   ideal_max: 120  },
    { id: 94, metric_name: "Shoulder Alignment",     metric_value: 0.71,  metric_unit: "deviation",  ideal_min: 0,    ideal_max: 3    },
    { id: 95, metric_name: "Shot Duration",          metric_value: 0.61,  metric_unit: "seconds",    ideal_min: 0.4,  ideal_max: 0.9  },
    { id: 96, metric_name: "Jump Height Estimate",   metric_value: 0.089, metric_unit: "normalized", ideal_min: 0.02, ideal_max: 0.18 },
    { id: 97, metric_name: "Motion Smoothness",      metric_value: 93.3,  metric_unit: "score",      ideal_min: 75,   ideal_max: 100  },
  ],
  recommendations: [
    {
      id: 28,
      recommendation_text: "Release angle of 67° is too high. Overly looping shots lose velocity and consistency. Target 45-55°.",
      metric_key: "release_angle",
      priority: 2,
    },
  ],
};

export default function DemoPage() {
  return <DemoLayout data={DEMO} />;
}
