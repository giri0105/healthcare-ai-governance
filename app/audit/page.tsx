"use client"

import { useState } from "react"
import { format, formatDistanceToNow } from "date-fns"
import {
  Search,
  Filter,
  Download,
  CheckCircle2,
  XCircle,
  AlertCircle,
  FileEdit,
  Plus,
  History,
  ArrowUpDown,
  Trash2,
} from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"

import { Header } from "@/components/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { mockAuditLogs, type AuditLog } from "@/lib/mock-data"
import { toast } from "sonner"

const changeTypeConfig = {
  create: { icon: Plus, color: "text-primary", badge: "bg-primary/10 text-primary" },
  update: { icon: FileEdit, color: "text-warning", badge: "bg-warning/10 text-warning" },
  delete: { icon: XCircle, color: "text-destructive", badge: "bg-destructive/10 text-destructive" },
  approve: { icon: CheckCircle2, color: "text-success", badge: "bg-success/10 text-success" },
  reject: { icon: XCircle, color: "text-destructive", badge: "bg-destructive/10 text-destructive" },
}

function TimelineItem({ log }: { log: AuditLog }) {
  const config = changeTypeConfig[log.changeType]
  const Icon = config.icon

  return (
    <div className="flex gap-4">
      <div className="flex flex-col items-center">
        <div className={`flex h-10 w-10 items-center justify-center rounded-full ${config.badge}`}>
          <Icon className="h-5 w-5" />
        </div>
        <div className="flex-1 w-px bg-border mt-2" />
      </div>
      <div className="flex-1 pb-8">
        <div className="flex items-start justify-between">
          <div>
            <p className={`font-medium ${config.color}`}>{log.action}</p>
            <p className="text-sm text-muted-foreground mt-1">{log.details}</p>
          </div>
          <span className="text-xs text-muted-foreground">
            {formatDistanceToNow(new Date(log.timestamp), { addSuffix: true })}
          </span>
        </div>
        <div className="flex items-center gap-4 mt-2 text-sm text-muted-foreground">
          <div className="flex items-center gap-2">
            <Avatar className="h-5 w-5">
              <AvatarFallback className="text-[8px]">
                {log.user.split(" ").map((n) => n[0]).join("")}
              </AvatarFallback>
            </Avatar>
            <span>{log.user}</span>
          </div>
          <span>-</span>
          <span>{log.role}</span>
          {log.decisionId && (
            <>
              <span>-</span>
              <Badge variant="outline" className="text-xs">
                {log.decisionId}
              </Badge>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default function AuditPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [typeFilter, setTypeFilter] = useState<string>("all")
  const [viewMode, setViewMode] = useState<"table" | "timeline">("table")
  const [isDeleting, setIsDeleting] = useState(false)

  const handleDeleteAll = async () => {
    setIsDeleting(true)
    try {
      const response = await fetch(`${API_ENDPOINTS.audits.deleteAll}?confirm=true`, {
        method: 'DELETE',
      })
      
      if (response.ok) {
        const data = await response.json()
        toast.success('All audit logs deleted', {
          description: `${data.deleted_count} logs were permanently deleted`
        })
        // In production, this would trigger a refresh of the logs
      } else {
        throw new Error('Failed to delete audit logs')
      }
    } catch (error) {
      toast.error('Error deleting audit logs', {
        description: error instanceof Error ? error.message : 'Unknown error'
      })
    } finally {
      setIsDeleting(false)
    }
  }

  const filteredLogs = mockAuditLogs.filter((log) => {
    if (typeFilter !== "all" && log.changeType !== typeFilter) return false
    if (
      searchQuery &&
      !log.action.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !log.user.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !log.details.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false
    }
    return true
  })

  const stats = {
    total: mockAuditLogs.length,
    approvals: mockAuditLogs.filter((l) => l.changeType === "approve").length,
    rejections: mockAuditLogs.filter((l) => l.changeType === "reject").length,
    updates: mockAuditLogs.filter((l) => l.changeType === "update").length,
  }

  return (
    <>
      <Header
        title="Audit Logs"
        description="Track all system activity and compliance records"
      />
      <main className="flex-1 p-6 space-y-6">
        {/* Stats */}
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Total Logs</p>
                  <p className="text-2xl font-bold">{stats.total}</p>
                </div>
                <History className="h-8 w-8 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Approvals</p>
                  <p className="text-2xl font-bold text-success">{stats.approvals}</p>
                </div>
                <CheckCircle2 className="h-8 w-8 text-success" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Rejections</p>
                  <p className="text-2xl font-bold text-destructive">{stats.rejections}</p>
                </div>
                <XCircle className="h-8 w-8 text-destructive" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Updates</p>
                  <p className="text-2xl font-bold text-warning">{stats.updates}</p>
                </div>
                <FileEdit className="h-8 w-8 text-warning" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-1 items-center gap-2">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search logs..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-8"
              />
            </div>
            <Select value={typeFilter} onValueChange={setTypeFilter}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Types</SelectItem>
                <SelectItem value="create">Create</SelectItem>
                <SelectItem value="update">Update</SelectItem>
                <SelectItem value="approve">Approve</SelectItem>
                <SelectItem value="reject">Reject</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="flex items-center gap-2">
            <AlertDialog>
              <AlertDialogTrigger asChild>
                <Button variant="destructive" size="sm">
                  <Trash2 className="mr-2 h-4 w-4" />
                  Delete All
                </Button>
              </AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
                  <AlertDialogDescription>
                    This will permanently delete ALL audit logs. This action cannot be undone.
                    This will remove all compliance records and audit trails from the system.
                  </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Cancel</AlertDialogCancel>
                  <AlertDialogAction 
                    onClick={handleDeleteAll}
                    disabled={isDeleting}
                    className="bg-destructive text-destructive-foreground"
                  >
                    {isDeleting ? 'Deleting...' : 'Yes, delete all logs'}
                  </AlertDialogAction>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
            <div className="flex items-center rounded-lg border p-1">
              <Button
                variant={viewMode === "table" ? "secondary" : "ghost"}
                size="sm"
                onClick={() => setViewMode("table")}
              >
                Table
              </Button>
              <Button
                variant={viewMode === "timeline" ? "secondary" : "ghost"}
                size="sm"
                onClick={() => setViewMode("timeline")}
              >
                Timeline
              </Button>
            </div>
            <Button variant="outline">
              <Download className="mr-2 h-4 w-4" />
              Export
            </Button>
          </div>
        </div>

        {/* Content */}
        {viewMode === "table" ? (
          <Card>
            <CardContent className="p-0">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-[180px]">
                      <Button variant="ghost" size="sm" className="-ml-3 h-8">
                        Timestamp
                        <ArrowUpDown className="ml-1 h-3 w-3" />
                      </Button>
                    </TableHead>
                    <TableHead>Action</TableHead>
                    <TableHead>User</TableHead>
                    <TableHead>Role</TableHead>
                    <TableHead className="hidden md:table-cell">Details</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead className="hidden lg:table-cell">Decision</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredLogs.map((log) => {
                    const config = changeTypeConfig[log.changeType]
                    const Icon = config.icon
                    return (
                      <TableRow key={log.id}>
                        <TableCell className="font-mono text-xs">
                          {format(new Date(log.timestamp), "MMM d, HH:mm:ss")}
                        </TableCell>
                        <TableCell className="font-medium">{log.action}</TableCell>
                        <TableCell>
                          <div className="flex items-center gap-2">
                            <Avatar className="h-6 w-6">
                              <AvatarFallback className="text-[10px]">
                                {log.user.split(" ").map((n) => n[0]).join("")}
                              </AvatarFallback>
                            </Avatar>
                            <span className="text-sm">{log.user}</span>
                          </div>
                        </TableCell>
                        <TableCell className="text-sm text-muted-foreground">
                          {log.role}
                        </TableCell>
                        <TableCell className="hidden max-w-[300px] md:table-cell">
                          <p className="text-sm text-muted-foreground line-clamp-1">
                            {log.details}
                          </p>
                        </TableCell>
                        <TableCell>
                          <Badge variant="outline" className={config.badge}>
                            <Icon className="mr-1 h-3 w-3" />
                            {log.changeType}
                          </Badge>
                        </TableCell>
                        <TableCell className="hidden lg:table-cell">
                          {log.decisionId ? (
                            <Badge variant="secondary" className="text-xs">
                              {log.decisionId}
                            </Badge>
                          ) : (
                            <span className="text-xs text-muted-foreground">-</span>
                          )}
                        </TableCell>
                      </TableRow>
                    )
                  })}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>Activity Timeline</CardTitle>
              <CardDescription>Chronological view of all system activity</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-0">
                {filteredLogs.map((log) => (
                  <TimelineItem key={log.id} log={log} />
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {filteredLogs.length === 0 && (
          <Card>
            <CardContent className="py-12 text-center">
              <History className="mx-auto h-12 w-12 text-muted-foreground" />
              <h3 className="mt-4 text-lg font-semibold">No logs found</h3>
              <p className="mt-2 text-sm text-muted-foreground">
                Try adjusting your search or filter criteria.
              </p>
            </CardContent>
          </Card>
        )}
      </main>
    </>
  )
}
