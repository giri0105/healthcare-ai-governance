"use client"

import { useState } from "react"
import Link from "next/link"
import { formatDistanceToNow } from "date-fns"
import {
  Clock,
  Eye,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  User,
  Calendar,
  ArrowRight,
  GripVertical,
} from "lucide-react"

import { Header } from "@/components/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { mockReviewItems, type ReviewItem } from "@/lib/mock-data"

const priorityConfig = {
  low: { color: "bg-muted text-muted-foreground", label: "Low" },
  medium: { color: "bg-warning/10 text-warning border-warning/20", label: "Medium" },
  high: { color: "bg-orange-500/10 text-orange-500 border-orange-500/20", label: "High" },
  urgent: { color: "bg-destructive/10 text-destructive border-destructive/20", label: "Urgent" },
}

const stageConfig = {
  pending: { icon: Clock, color: "text-muted-foreground", label: "Pending Review" },
  in_review: { icon: Eye, color: "text-warning", label: "In Review" },
  approved: { icon: CheckCircle2, color: "text-success", label: "Approved" },
  rejected: { icon: XCircle, color: "text-destructive", label: "Rejected" },
}

function ReviewCard({ item }: { item: ReviewItem }) {
  const decision = item.decision
  const priority = priorityConfig[item.priority]

  const getScoreColor = (score: number, type: "factuality" | "bias") => {
    if (type === "factuality") {
      if (score >= 90) return "bg-success"
      if (score >= 75) return "bg-warning"
      return "bg-destructive"
    }
    if (score <= 5) return "bg-success"
    if (score <= 10) return "bg-warning"
    return "bg-destructive"
  }

  return (
    <Card className="group cursor-grab active:cursor-grabbing transition-shadow hover:shadow-md">
      <CardContent className="p-4 space-y-3">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2">
            <GripVertical className="h-4 w-4 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
            <Badge variant="outline" className={priority.color}>
              {item.priority === "urgent" && (
                <AlertTriangle className="mr-1 h-3 w-3" />
              )}
              {priority.label}
            </Badge>
          </div>
          <Link href={`/decisions/${decision.id}`}>
            <Badge variant="secondary" className="text-xs hover:bg-secondary/80">
              {decision.id}
            </Badge>
          </Link>
        </div>

        <div>
          <h4 className="font-medium line-clamp-2">{decision.summary}</h4>
          <div className="flex items-center gap-2 mt-1 text-sm text-muted-foreground">
            <span>{decision.patientName}</span>
            <span>-</span>
            <span>{decision.department}</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Factuality</p>
            <div className="flex items-center gap-2">
              <Progress
                value={decision.factualityScore}
                className="h-1.5 flex-1"
                indicatorClassName={getScoreColor(decision.factualityScore, "factuality")}
              />
              <span className="text-xs font-medium">{decision.factualityScore}%</span>
            </div>
          </div>
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground">Bias</p>
            <div className="flex items-center gap-2">
              <Progress
                value={decision.biasScore * 5}
                className="h-1.5 flex-1"
                indicatorClassName={getScoreColor(decision.biasScore, "bias")}
              />
              <span className="text-xs font-medium">{decision.biasScore}%</span>
            </div>
          </div>
        </div>

        {item.notes.length > 0 && (
          <p className="text-xs text-muted-foreground italic line-clamp-2">
            Note: {item.notes[0]}
          </p>
        )}

        <div className="flex items-center justify-between pt-2 border-t">
          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <Calendar className="h-3 w-3" />
            <span>Due {formatDistanceToNow(new Date(item.dueDate), { addSuffix: true })}</span>
          </div>
          {item.assignedTo ? (
            <Avatar className="h-6 w-6">
              <AvatarFallback className="text-[10px] bg-primary text-primary-foreground">
                {item.assignedTo.split(" ").map((n) => n[0]).join("")}
              </AvatarFallback>
            </Avatar>
          ) : (
            <Badge variant="outline" className="text-xs">
              Unassigned
            </Badge>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

function KanbanColumn({
  stage,
  items,
  onApprove,
  onReject,
}: {
  stage: keyof typeof stageConfig
  items: ReviewItem[]
  onApprove?: (id: string) => void
  onReject?: (id: string) => void
}) {
  const config = stageConfig[stage]
  const Icon = config.icon

  return (
    <div className="flex flex-col min-w-[320px] lg:min-w-0">
      <div className="flex items-center justify-between mb-4 pb-2 border-b">
        <div className="flex items-center gap-2">
          <Icon className={`h-4 w-4 ${config.color}`} />
          <h3 className="font-semibold">{config.label}</h3>
          <Badge variant="secondary" className="ml-1">
            {items.length}
          </Badge>
        </div>
      </div>
      <div className="space-y-3 flex-1 min-h-[200px]">
        {items.map((item) => (
          <div key={item.id}>
            <ReviewCard item={item} />
            {stage === "in_review" && (
              <div className="flex gap-2 mt-2">
                <Button
                  variant="outline"
                  size="sm"
                  className="flex-1 text-destructive hover:text-destructive bg-transparent"
                  onClick={() => onReject?.(item.id)}
                >
                  <XCircle className="mr-1 h-3 w-3" />
                  Reject
                </Button>
                <Button
                  size="sm"
                  className="flex-1"
                  onClick={() => onApprove?.(item.id)}
                >
                  <CheckCircle2 className="mr-1 h-3 w-3" />
                  Approve
                </Button>
              </div>
            )}
          </div>
        ))}
        {items.length === 0 && (
          <div className="flex items-center justify-center h-32 rounded-lg border border-dashed text-muted-foreground text-sm">
            No items
          </div>
        )}
      </div>
    </div>
  )
}

export default function ReviewPage() {
  const [items, setItems] = useState(mockReviewItems)

  const pendingItems = items.filter((item) => item.stage === "pending")
  const inReviewItems = items.filter((item) => item.stage === "in_review")
  const approvedItems = items.filter((item) => item.stage === "approved")
  const rejectedItems = items.filter((item) => item.stage === "rejected")

  const handleApprove = (id: string) => {
    setItems((prev) =>
      prev.map((item) =>
        item.id === id ? { ...item, stage: "approved" as const } : item
      )
    )
  }

  const handleReject = (id: string) => {
    setItems((prev) =>
      prev.map((item) =>
        item.id === id ? { ...item, stage: "rejected" as const } : item
      )
    )
  }

  const totalPending = pendingItems.length + inReviewItems.length
  const urgentCount = items.filter((item) => item.priority === "urgent").length

  return (
    <>
      <Header
        title="Human Review Queue"
        description="Review and approve AI-generated healthcare decisions"
      />
      <main className="flex-1 p-6 space-y-6">
        {/* Stats */}
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Pending Reviews</p>
                  <p className="text-2xl font-bold">{totalPending}</p>
                </div>
                <Clock className="h-8 w-8 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Urgent Items</p>
                  <p className="text-2xl font-bold text-destructive">{urgentCount}</p>
                </div>
                <AlertTriangle className="h-8 w-8 text-destructive" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Approved Today</p>
                  <p className="text-2xl font-bold text-success">{approvedItems.length}</p>
                </div>
                <CheckCircle2 className="h-8 w-8 text-success" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Rejected Today</p>
                  <p className="text-2xl font-bold">{rejectedItems.length}</p>
                </div>
                <XCircle className="h-8 w-8 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Kanban Board */}
        <Card>
          <CardHeader>
            <CardTitle>Review Board</CardTitle>
            <CardDescription>
              Drag and drop items between columns or use action buttons to review
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid gap-6 lg:grid-cols-4 overflow-x-auto pb-4">
              <KanbanColumn stage="pending" items={pendingItems} />
              <KanbanColumn
                stage="in_review"
                items={inReviewItems}
                onApprove={handleApprove}
                onReject={handleReject}
              />
              <KanbanColumn stage="approved" items={approvedItems} />
              <KanbanColumn stage="rejected" items={rejectedItems} />
            </div>
          </CardContent>
        </Card>
      </main>
    </>
  )
}
