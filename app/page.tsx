import { Header } from "@/components/header"
import { MetricsCards } from "@/components/dashboard/metrics-cards"
import {
  DecisionTrendChart,
  BiasDriftChart,
  DecisionTypeChart,
  DepartmentChart,
} from "@/components/dashboard/decision-charts"
import { RecentDecisions, RecentAuditLogs } from "@/components/dashboard/recent-activity"
import { ScoreGauges } from "@/components/dashboard/score-gauges"

export default function DashboardPage() {
  return (
    <>
      <Header
        title="Dashboard"
        description="AI Governance overview and real-time metrics"
      />
      <main className="flex-1 space-y-6 p-6 bg-gradient-to-br from-background via-background to-primary/5">
        <MetricsCards />

        <div className="grid gap-6 lg:grid-cols-3">
          <DecisionTrendChart />
          <ScoreGauges />
        </div>

        <div className="grid gap-6 lg:grid-cols-3">
          <BiasDriftChart />
          <DecisionTypeChart />
          <DepartmentChart />
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <RecentDecisions />
          <RecentAuditLogs />
        </div>
      </main>
    </>
  )
}
