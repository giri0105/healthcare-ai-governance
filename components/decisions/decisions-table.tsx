"use client"

import { useState } from "react"
import Link from "next/link"
import { formatDistanceToNow } from "date-fns"
import {
  CheckCircle2,
  XCircle,
  AlertCircle,
  Clock,
  MoreHorizontal,
  Eye,
  Edit,
  Trash2,
  ArrowUpDown,
  Filter,
} from "lucide-react"

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Input } from "@/components/ui/input"
import { Progress } from "@/components/ui/progress"
import { mockDecisions, type AIDecision } from "@/lib/mock-data"

const statusConfig = {
  approved: {
    icon: CheckCircle2,
    className: "text-success",
    badge: "bg-success/10 text-success border-success/20",
  },
  pending: {
    icon: Clock,
    className: "text-warning",
    badge: "bg-warning/10 text-warning border-warning/20",
  },
  rejected: {
    icon: XCircle,
    className: "text-destructive",
    badge: "bg-destructive/10 text-destructive border-destructive/20",
  },
  flagged: {
    icon: AlertCircle,
    className: "text-destructive",
    badge: "bg-destructive/10 text-destructive border-destructive/20",
  },
}

const riskConfig = {
  low: "bg-success/10 text-success border-success/20",
  medium: "bg-warning/10 text-warning border-warning/20",
  high: "bg-orange-500/10 text-orange-500 border-orange-500/20",
  critical: "bg-destructive/10 text-destructive border-destructive/20",
}

function ScoreBadge({ score, type }: { score: number; type: "factuality" | "bias" }) {
  const getColor = () => {
    if (type === "factuality") {
      if (score >= 90) return "text-success"
      if (score >= 75) return "text-warning"
      return "text-destructive"
    }
    // For bias, lower is better
    if (score <= 5) return "text-success"
    if (score <= 10) return "text-warning"
    return "text-destructive"
  }

  const getProgressColor = () => {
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
    <div className="flex items-center gap-2 min-w-[100px]">
      <Progress
        value={type === "factuality" ? score : Math.min(score * 5, 100)}
        className="h-2 w-12"
        indicatorClassName={getProgressColor()}
      />
      <span className={`text-sm font-medium ${getColor()}`}>{score}%</span>
    </div>
  )
}

export function DecisionsTable() {
  const [statusFilter, setStatusFilter] = useState<string>("all")
  const [typeFilter, setTypeFilter] = useState<string>("all")
  const [searchQuery, setSearchQuery] = useState("")

  const filteredDecisions = mockDecisions.filter((decision) => {
    if (statusFilter !== "all" && decision.status !== statusFilter) return false
    if (typeFilter !== "all" && decision.decisionType !== typeFilter) return false
    if (
      searchQuery &&
      !decision.patientId.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !decision.patientName.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !decision.summary.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false
    }
    return true
  })

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-1 items-center gap-2">
          <Input
            placeholder="Search patients, IDs..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="max-w-xs"
          />
          <Filter className="h-4 w-4 text-muted-foreground" />
        </div>
        <div className="flex items-center gap-2">
          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger className="w-[140px]">
              <SelectValue placeholder="Status" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Status</SelectItem>
              <SelectItem value="approved">Approved</SelectItem>
              <SelectItem value="pending">Pending</SelectItem>
              <SelectItem value="rejected">Rejected</SelectItem>
              <SelectItem value="flagged">Flagged</SelectItem>
            </SelectContent>
          </Select>
          <Select value={typeFilter} onValueChange={setTypeFilter}>
            <SelectTrigger className="w-[140px]">
              <SelectValue placeholder="Type" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Types</SelectItem>
              <SelectItem value="diagnosis">Diagnosis</SelectItem>
              <SelectItem value="treatment">Treatment</SelectItem>
              <SelectItem value="medication">Medication</SelectItem>
              <SelectItem value="report">Report</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-[100px]">
                <Button variant="ghost" size="sm" className="-ml-3 h-8">
                  ID
                  <ArrowUpDown className="ml-1 h-3 w-3" />
                </Button>
              </TableHead>
              <TableHead>Patient</TableHead>
              <TableHead>Type</TableHead>
              <TableHead className="hidden md:table-cell">Summary</TableHead>
              <TableHead>Factuality</TableHead>
              <TableHead>Bias</TableHead>
              <TableHead>Risk</TableHead>
              <TableHead>Status</TableHead>
              <TableHead className="hidden lg:table-cell">Created</TableHead>
              <TableHead className="w-[50px]"></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredDecisions.map((decision) => {
              const StatusIcon = statusConfig[decision.status].icon
              return (
                <TableRow key={decision.id}>
                  <TableCell>
                    <Link
                      href={`/decisions/${decision.id}`}
                      className="font-medium text-primary hover:underline"
                    >
                      {decision.id}
                    </Link>
                  </TableCell>
                  <TableCell>
                    <div>
                      <p className="font-medium">{decision.patientName}</p>
                      <p className="text-xs text-muted-foreground">{decision.patientId}</p>
                    </div>
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className="capitalize">
                      {decision.decisionType}
                    </Badge>
                  </TableCell>
                  <TableCell className="hidden max-w-[300px] md:table-cell">
                    <p className="line-clamp-1 text-sm text-muted-foreground">
                      {decision.summary}
                    </p>
                  </TableCell>
                  <TableCell>
                    <ScoreBadge score={decision.factualityScore} type="factuality" />
                  </TableCell>
                  <TableCell>
                    <ScoreBadge score={decision.biasScore} type="bias" />
                  </TableCell>
                  <TableCell>
                    <Badge variant="outline" className={`capitalize ${riskConfig[decision.riskLevel]}`}>
                      {decision.riskLevel}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <div className="flex items-center gap-1.5">
                      <StatusIcon className={`h-4 w-4 ${statusConfig[decision.status].className}`} />
                      <Badge variant="outline" className={`capitalize ${statusConfig[decision.status].badge}`}>
                        {decision.status}
                      </Badge>
                    </div>
                  </TableCell>
                  <TableCell className="hidden lg:table-cell">
                    <span className="text-sm text-muted-foreground">
                      {formatDistanceToNow(new Date(decision.createdAt), { addSuffix: true })}
                    </span>
                  </TableCell>
                  <TableCell>
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <MoreHorizontal className="h-4 w-4" />
                          <span className="sr-only">Actions</span>
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem asChild>
                          <Link href={`/decisions/${decision.id}`}>
                            <Eye className="mr-2 h-4 w-4" />
                            View Details
                          </Link>
                        </DropdownMenuItem>
                        <DropdownMenuItem>
                          <Edit className="mr-2 h-4 w-4" />
                          Edit
                        </DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem className="text-destructive">
                          <Trash2 className="mr-2 h-4 w-4" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
      </div>

      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <p>Showing {filteredDecisions.length} of {mockDecisions.length} decisions</p>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" disabled>
            Previous
          </Button>
          <Button variant="outline" size="sm" disabled>
            Next
          </Button>
        </div>
      </div>
    </div>
  )
}
