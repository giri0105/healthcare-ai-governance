"use client"

import Link from "next/link"
import { formatDistanceToNow } from "date-fns"
import { CheckCircle2, XCircle, AlertCircle, Clock, ArrowRight } from "lucide-react"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { mockDecisions, mockAuditLogs } from "@/lib/mock-data"

const statusConfig = {
  approved: {
    icon: CheckCircle2,
    className: "text-green-600",
    badge: "bg-green-50 text-green-700 hover:bg-green-100 border-green-200",
  },
  pending: {
    icon: Clock,
    className: "text-amber-600",
    badge: "bg-amber-50 text-amber-700 hover:bg-amber-100 border-amber-200",
  },
  rejected: {
    icon: XCircle,
    className: "text-red-600",
    badge: "bg-red-50 text-red-700 hover:bg-red-100 border-red-200",
  },
  flagged: {
    icon: AlertCircle,
    className: "text-red-600",
    badge: "bg-red-50 text-red-700 hover:bg-red-100 border-red-200",
  },
}

export function RecentDecisions() {
  const recentDecisions = mockDecisions.slice(0, 5)

  return (
    <Card className="bg-white border-green-100">
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="text-slate-900">Recent Decisions</CardTitle>
          <CardDescription className="text-slate-600">Latest AI-generated healthcare decisions</CardDescription>
        </div>
        <Button variant="ghost" size="sm" asChild>
          <Link href="/decisions">
            View all
            <ArrowRight className="ml-1 h-4 w-4" />
          </Link>
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {recentDecisions.map((decision) => {
            const StatusIcon = statusConfig[decision.status].icon
            return (
              <div
                key={decision.id}
                className="flex items-start justify-between gap-4 rounded-lg border border-green-200 p-3 transition-colors hover:bg-green-50/30"
              >
                <div className="flex items-start gap-3">
                  <StatusIcon
                    className={`mt-0.5 h-5 w-5 ${statusConfig[decision.status].className}`}
                  />
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <Link
                        href={`/decisions/${decision.id}`}
                        className="font-medium text-slate-900 hover:underline"
                      >
                        {decision.id}
                      </Link>
                      <Badge variant="outline" className="text-xs capitalize border-green-200">
                        {decision.decisionType}
                      </Badge>
                    </div>
                    <p className="text-sm text-slate-700 line-clamp-1">
                      {decision.summary}
                    </p>
                    <div className="flex items-center gap-2 text-xs text-slate-600">
                      <span>{decision.patientId}</span>
                      <span>-</span>
                      <span>{decision.department}</span>
                    </div>
                  </div>
                </div>
                <div className="flex flex-col items-end gap-1">
                  <Badge className={statusConfig[decision.status].badge}>
                    {decision.status}
                  </Badge>
                  <span className="text-xs text-slate-600">
                    {formatDistanceToNow(new Date(decision.createdAt), {
                      addSuffix: true,
                    })}
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}

export function RecentAuditLogs() {
  const recentLogs = mockAuditLogs.slice(0, 5)

  const getActionColor = (changeType: string) => {
    switch (changeType) {
      case "approve":
        return "text-green-700"
      case "reject":
        return "text-red-700"
      case "create":
        return "text-green-600"
      default:
        return "text-slate-700"
    }
  }

  return (
    <Card className="bg-white border-green-100">
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle className="text-slate-900">Audit Trail</CardTitle>
          <CardDescription className="text-slate-600">Recent system activity and changes</CardDescription>
        </div>
        <Button variant="ghost" size="sm" asChild>
          <Link href="/audit">
            View all
            <ArrowRight className="ml-1 h-4 w-4" />
          </Link>
        </Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {recentLogs.map((log) => (
            <div
              key={log.id}
              className="flex items-start gap-3 rounded-lg border border-green-200 p-3"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-green-100 text-xs font-medium text-green-800">
                {log.user.split(" ").map((n) => n[0]).join("")}
              </div>
              <div className="flex-1 space-y-1">
                <div className="flex items-center justify-between">
                  <p className={`text-sm font-medium ${getActionColor(log.changeType)}`}>
                    {log.action}
                  </p>
                  <span className="text-xs text-slate-600">
                    {formatDistanceToNow(new Date(log.timestamp), {
                      addSuffix: true,
                    })}
                  </span>
                </div>
                <p className="text-sm text-slate-700">{log.details}</p>
                <div className="flex items-center gap-2 text-xs text-slate-600">
                  <span>{log.user}</span>
                  <span>-</span>
                  <span>{log.role}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
