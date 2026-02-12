"use client"

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  XAxis,
  YAxis,
} from "recharts"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import {
  ChartConfig,
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
} from "@/components/ui/chart"
import { mockDashboardMetrics } from "@/lib/mock-data"

const decisionChartConfig = {
  approved: {
    label: "Approved",
    color: "hsl(var(--chart-2))",
  },
  rejected: {
    label: "Rejected",
    color: "hsl(var(--chart-4))",
  },
} satisfies ChartConfig

const biasChartConfig = {
  score: {
    label: "Bias Score",
    color: "hsl(var(--chart-1))",
  },
} satisfies ChartConfig

const typeChartConfig = {
  count: {
    label: "Count",
    color: "hsl(var(--chart-1))",
  },
} satisfies ChartConfig

const COLORS = [
  "hsl(var(--chart-1))",
  "hsl(var(--chart-2))",
  "hsl(var(--chart-3))",
  "hsl(var(--chart-4))",
]

export function DecisionTrendChart() {
  const data = mockDashboardMetrics.decisionsByDay.map((item) => ({
    date: new Date(item.date).toLocaleDateString("en-US", { weekday: "short" }),
    approved: item.approved,
    rejected: item.rejected,
  }))

  return (
    <Card className="col-span-2 bg-white border-green-100">
      <CardHeader>
        <CardTitle className="text-slate-900">Decision Trends</CardTitle>
        <CardDescription className="text-slate-600">AI decisions approved vs rejected over the past week</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={decisionChartConfig} className="h-[300px] w-full">
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis
              dataKey="date"
              tickLine={false}
              axisLine={false}
              className="text-xs"
            />
            <YAxis tickLine={false} axisLine={false} className="text-xs" />
            <ChartTooltip content={<ChartTooltipContent />} />
            <Area
              type="monotone"
              dataKey="approved"
              stackId="1"
              stroke="var(--color-approved)"
              fill="var(--color-approved)"
              fillOpacity={0.6}
            />
            <Area
              type="monotone"
              dataKey="rejected"
              stackId="1"
              stroke="var(--color-rejected)"
              fill="var(--color-rejected)"
              fillOpacity={0.6}
            />
          </AreaChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}

export function BiasDriftChart() {
  const data = mockDashboardMetrics.biasOverTime.map((item) => ({
    date: new Date(item.date).toLocaleDateString("en-US", { weekday: "short" }),
    score: item.score,
  }))

  return (
    <Card className="bg-white border-green-100">
      <CardHeader>
        <CardTitle className="text-slate-900">Bias Drift Monitor</CardTitle>
        <CardDescription className="text-slate-600">Average bias score trend over time</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={biasChartConfig} className="h-[300px] w-full">
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis
              dataKey="date"
              tickLine={false}
              axisLine={false}
              className="text-xs"
            />
            <YAxis
              tickLine={false}
              axisLine={false}
              className="text-xs"
              domain={[0, 10]}
            />
            <ChartTooltip content={<ChartTooltipContent />} />
            <Area
              type="monotone"
              dataKey="score"
              stroke="var(--color-score)"
              fill="var(--color-score)"
              fillOpacity={0.3}
            />
          </AreaChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}

export function DecisionTypeChart() {
  return (
    <Card className="bg-white border-green-100">
      <CardHeader>
        <CardTitle className="text-slate-900">Decisions by Type</CardTitle>
        <CardDescription className="text-slate-600">Distribution of AI decision categories</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={typeChartConfig} className="h-[300px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <ChartTooltip content={<ChartTooltipContent />} />
              <Pie
                data={mockDashboardMetrics.decisionsByType}
                dataKey="count"
                nameKey="type"
                cx="50%"
                cy="50%"
                outerRadius={100}
                label={({ type, percent }) =>
                  `${type} ${(percent * 100).toFixed(0)}%`
                }
                labelLine={false}
              >
                {mockDashboardMetrics.decisionsByType.map((_, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
            </PieChart>
          </ResponsiveContainer>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}

export function DepartmentChart() {
  return (
    <Card className="col-span-2 bg-white border-green-100">
      <CardHeader>
        <CardTitle className="text-slate-900">Department Performance</CardTitle>
        <CardDescription className="text-slate-600">AI decisions and average factuality by department</CardDescription>
      </CardHeader>
      <CardContent>
        <ChartContainer config={typeChartConfig} className="h-[300px] w-full">
          <BarChart data={mockDashboardMetrics.departmentMetrics} layout="vertical">
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis type="number" tickLine={false} axisLine={false} className="text-xs" />
            <YAxis
              dataKey="department"
              type="category"
              tickLine={false}
              axisLine={false}
              className="text-xs"
              width={80}
            />
            <ChartTooltip content={<ChartTooltipContent />} />
            <Bar dataKey="decisions" fill="hsl(var(--chart-1))" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}
