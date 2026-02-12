"use client"

import { Brain, AlertTriangle, Clock, ShieldAlert, TrendingUp, TrendingDown } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { mockDashboardMetrics } from "@/lib/mock-data"

const metrics = [
  {
    title: "Total AI Decisions",
    value: mockDashboardMetrics.totalDecisions.toLocaleString(),
    change: "+12.5%",
    trend: "up" as const,
    icon: Brain,
    description: "This month",
  },
  {
    title: "High Risk Decisions",
    value: mockDashboardMetrics.highRiskDecisions.toString(),
    change: "-8.2%",
    trend: "down" as const,
    icon: AlertTriangle,
    description: "Flagged for review",
    variant: "warning" as const,
  },
  {
    title: "Pending Reviews",
    value: mockDashboardMetrics.pendingReviews.toString(),
    change: "+3",
    trend: "up" as const,
    icon: Clock,
    description: "Awaiting approval",
  },
  {
    title: "Policy Violations",
    value: mockDashboardMetrics.policyViolations.toString(),
    change: "-2",
    trend: "down" as const,
    icon: ShieldAlert,
    description: "This week",
    variant: "destructive" as const,
  },
]

export function MetricsCards() {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {metrics.map((metric) => (
        <Card key={metric.title} className="border-l-4 hover:shadow-lg transition-shadow duration-200 medical-card" style={{
          borderLeftColor: metric.variant === "warning" ? "hsl(var(--warning))" : metric.variant === "destructive" ? "hsl(var(--destructive))" : "hsl(var(--primary))"
        }}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-semibold text-muted-foreground tracking-tight">
              {metric.title}
            </CardTitle>
            <div className={`p-2 rounded-lg ${
              metric.variant === "warning"
                ? "bg-warning/10 text-warning"
                : metric.variant === "destructive"
                  ? "bg-destructive/10 text-destructive"
                  : "bg-primary/10 text-primary"
            }`}>
              <metric.icon className="h-4 w-4" />
            </div>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-foreground tracking-tight">{metric.value}</div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground mt-1">
              {metric.trend === "up" ? (
                <TrendingUp className="h-3 w-3 text-success" />
              ) : (
                <TrendingDown className="h-3 w-3 text-success" />
              )}
              <span
                className={`font-semibold ${
                  metric.trend === "down" ? "text-success" : "text-muted-foreground"
                }`}
              >
                {metric.change}
              </span>
              <span className="font-medium">{metric.description}</span>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
