"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { mockDashboardMetrics } from "@/lib/mock-data"

export function ScoreGauges() {
  const factuality = mockDashboardMetrics.averageFactuality
  const bias = mockDashboardMetrics.averageBias

  const getFactualityColor = (score: number) => {
    if (score >= 90) return "bg-green-600"
    if (score >= 75) return "bg-amber-500"
    return "bg-red-500"
  }

  const getBiasColor = (score: number) => {
    if (score <= 5) return "bg-green-600"
    if (score <= 10) return "bg-amber-500"
    return "bg-red-500"
  }

  return (
    <Card className="bg-white border-green-100">
      <CardHeader>
        <CardTitle className="text-slate-900">Platform Health</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate-700">Average Factuality Score</span>
            <span className="text-2xl font-bold text-slate-900">{factuality}%</span>
          </div>
          <Progress
            value={factuality}
            className="h-3"
            indicatorClassName={getFactualityColor(factuality)}
          />
          <p className="text-xs text-slate-600">
            Based on evidence matching across all AI outputs
          </p>
        </div>

        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate-700">Average Bias Score</span>
            <span className="text-2xl font-bold text-slate-900">{bias}%</span>
          </div>
          <Progress
            value={bias * 10}
            className="h-3"
            indicatorClassName={getBiasColor(bias)}
          />
          <p className="text-xs text-slate-600">
            Lower is better - measures demographic fairness
          </p>
        </div>

        <div className="grid grid-cols-2 gap-4 pt-4 border-t border-green-100">
          <div className="text-center">
            <p className="text-2xl font-bold text-green-600">98.2%</p>
            <p className="text-xs text-slate-600">Model Uptime</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-slate-900">1.2s</p>
            <p className="text-xs text-slate-600">Avg Response Time</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
