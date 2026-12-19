"use client";

import { useRef, useCallback } from "react";
import { formatDuration } from "@/lib/utils";

const CLIP_DURATION = 3;

interface Props {
  duration: number;
  startTime: number;
  endTime: number;
  onChange: (start: number, end: number) => void;
}

export function ClipTimelineSelector({ duration, startTime, onChange }: Props) {
  const trackRef = useRef<HTMLDivElement>(null);

  const maxStart = Math.max(0, duration - CLIP_DURATION);
  const endTime = Math.min(duration, startTime + CLIP_DURATION);

  const posToStart = useCallback(
    (clientX: number): number => {
      const track = trackRef.current;
      if (!track) return 0;
      const { left, width } = track.getBoundingClientRect();
      return Math.max(0, Math.min(maxStart, ((clientX - left) / width) * duration));
    },
    [duration, maxStart]
  );

  const startDrag = useCallback(
    (e: React.MouseEvent) => {
      e.preventDefault();
      const onMove = (ev: MouseEvent) => {
        const s = posToStart(ev.clientX);
        onChange(s, s + CLIP_DURATION);
      };
      const onUp = () => {
        window.removeEventListener("mousemove", onMove);
        window.removeEventListener("mouseup", onUp);
      };
      window.addEventListener("mousemove", onMove);
      window.addEventListener("mouseup", onUp);
    },
    [posToStart, onChange]
  );

  const handleTrackClick = useCallback(
    (e: React.MouseEvent<HTMLDivElement>) => {
      const s = posToStart(e.clientX);
      onChange(s, s + CLIP_DURATION);
    },
    [posToStart, onChange]
  );

  const startPct = (startTime / duration) * 100;
  const endPct = (endTime / duration) * 100;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between text-xs text-muted-foreground">
        <span>{formatDuration(startTime)}</span>
        <span className="font-medium text-primary">3s clip</span>
        <span>{formatDuration(endTime)}</span>
      </div>

      <div
        ref={trackRef}
        className="relative h-8 bg-muted rounded-lg overflow-visible select-none cursor-pointer"
        onClick={handleTrackClick}
      >
        <div className="absolute inset-0 flex items-center">
          <div className="w-full h-2 bg-secondary rounded-full" />
        </div>

        <div
          className="absolute top-1/2 -translate-y-1/2 h-4 rounded bg-primary/30"
          style={{ left: `${startPct}%`, width: `${endPct - startPct}%` }}
        />

        <div
          onMouseDown={startDrag}
          onClick={(e) => e.stopPropagation()}
          className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-4 h-6 rounded bg-primary hover:bg-primary/80 cursor-ew-resize z-10 flex items-center justify-center"
          style={{ left: `${startPct}%` }}
        >
          <div className="w-0.5 h-3 bg-white/50 rounded-full" />
        </div>
      </div>

      <p className="text-xs text-muted-foreground text-center">
        Drag to set start — clip ends at {formatDuration(endTime)}
      </p>
    </div>
  );
}
