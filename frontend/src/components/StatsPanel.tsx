"use client";

import React, { useEffect, useState } from "react";
import { Activity, Database, FileText, Image as ImageIcon } from "lucide-react";
import { fetchHealth, fetchStats } from "@/lib/api";
import type { CollectionStats, HealthResponse } from "@/types";

export function StatsPanel() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [stats, setStats] = useState<CollectionStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [h, s] = await Promise.all([fetchHealth(), fetchStats()]);
        setHealth(h);
        setStats(s);
      } catch {
        // Silently fail – server may be starting
      } finally {
        setLoading(false);
      }
    }
    load();
    // Refresh every 30s
    const interval = setInterval(load, 30_000);
    return () => clearInterval(interval);
  }, []);

  const statusColor =
    health?.status === "healthy"
      ? "text-green-500"
      : health?.status === "degraded"
      ? "text-yellow-500"
      : "text-red-500";

  return (
    <div className="space-y-3">
      <h2 className="text-sm font-semibold text-slate-700 uppercase tracking-wider">
        System Status
      </h2>

      {/* Health */}
      <div className="rounded-xl border border-slate-200 bg-slate-50 p-3">
        <div className="flex items-center gap-2 mb-2">
          <Activity size={14} className={loading ? "text-slate-400" : statusColor} />
          <span className="text-xs font-medium text-slate-600">
            {loading ? "Checking…" : health?.status ?? "Offline"}
          </span>
          {health?.version && (
            <span className="ml-auto text-xs text-slate-400">v{health.version}</span>
          )}
        </div>
        {health?.services && (
          <div className="space-y-1">
            {Object.entries(health.services).map(([svc, status]) => (
              <div key={svc} className="flex items-center justify-between text-xs">
                <span className="text-slate-500 capitalize">{svc.replace("_", " ")}</span>
                <span className={status.includes("healthy") || status === "configured" ? "text-green-500" : "text-red-400"}>
                  {status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Vector store stats */}
      {stats && (
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-2">
          <div className="flex items-center gap-2">
            <Database size={14} className="text-slate-400" />
            <span className="text-xs font-medium text-slate-600">Vector Store</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <StatCard
              icon={<FileText size={12} />}
              label="Text chunks"
              value={stats.text_chunks}
              color="text-blue-500"
            />
            <StatCard
              icon={<ImageIcon size={12} />}
              label="Images"
              value={stats.image_chunks}
              color="text-purple-500"
            />
            <StatCard
              icon={<FileText size={12} />}
              label="Documents"
              value={stats.total_documents}
              color="text-green-500"
            />
            <StatCard
              icon={<ImageIcon size={12} />}
              label="Total images"
              value={stats.total_images}
              color="text-orange-500"
            />
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  color: string;
}) {
  return (
    <div className="bg-white rounded-lg p-2 border border-slate-100">
      <div className={`flex items-center gap-1 ${color} mb-1`}>
        {icon}
        <span className="text-[10px] font-medium uppercase tracking-wide">{label}</span>
      </div>
      <p className="text-lg font-bold text-slate-700">{value.toLocaleString()}</p>
    </div>
  );
}
