"use client"

import { useState } from "react"
import { format } from "date-fns"
import {
  Shield,
  Scale,
  Heart,
  CheckCircle2,
  AlertTriangle,
  Plus,
  Edit,
  MoreHorizontal,
  Search,
  FileText,
  ShieldAlert,
  ShieldCheck,
  Zap,
} from "lucide-react"

import { Header } from "@/components/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion"
import { Switch } from "@/components/ui/switch"
import { mockPolicies, type Policy } from "@/lib/mock-data"
import { NewPolicyDialog } from "@/components/policies/new-policy-dialog"

const categoryConfig = {
  ethics: { icon: Scale, color: "text-primary", badge: "bg-primary/10 text-primary" },
  compliance: { icon: Shield, color: "text-warning", badge: "bg-warning/10 text-warning" },
  safety: { icon: Heart, color: "text-destructive", badge: "bg-destructive/10 text-destructive" },
  quality: { icon: CheckCircle2, color: "text-success", badge: "bg-success/10 text-success" },
}

const statusConfig = {
  active: { label: "Active", badge: "bg-success/10 text-success border-success/20" },
  draft: { label: "Draft", badge: "bg-muted text-muted-foreground" },
  archived: { label: "Archived", badge: "bg-muted text-muted-foreground" },
}

const enforcementConfig = {
  block: { icon: ShieldAlert, label: "Block", color: "text-destructive" },
  warn: { icon: AlertTriangle, label: "Warn", color: "text-warning" },
  log: { icon: FileText, label: "Log Only", color: "text-muted-foreground" },
}

const severityColors = {
  low: "bg-muted text-muted-foreground",
  medium: "bg-warning/10 text-warning",
  high: "bg-destructive/10 text-destructive",
}

function PolicyCard({ policy }: { policy: Policy }) {
  const [enabled, setEnabled] = useState(policy.status === "active")
  const category = categoryConfig[policy.category]
  const status = statusConfig[policy.status]
  const enforcement = enforcementConfig[policy.enforcementLevel]
  const CategoryIcon = category.icon
  const EnforcementIcon = enforcement.icon

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div className={`flex h-10 w-10 items-center justify-center rounded-lg ${category.badge}`}>
              <CategoryIcon className="h-5 w-5" />
            </div>
            <div>
              <CardTitle className="text-base">{policy.name}</CardTitle>
              <CardDescription className="mt-1">{policy.description}</CardDescription>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Switch checked={enabled} onCheckedChange={setEnabled} />
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" size="icon" className="h-8 w-8">
                  <MoreHorizontal className="h-4 w-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuItem>
                  <Edit className="mr-2 h-4 w-4" />
                  Edit Policy
                </DropdownMenuItem>
                <DropdownMenuItem>
                  <FileText className="mr-2 h-4 w-4" />
                  View History
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="text-destructive">Archive</DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
        <div className="flex items-center gap-2 mt-3 pt-3 border-t">
          <Badge variant="outline" className={status.badge}>
            {status.label}
          </Badge>
          <Badge variant="outline" className="capitalize">
            {policy.category}
          </Badge>
          <div className={`flex items-center gap-1 text-xs ${enforcement.color}`}>
            <EnforcementIcon className="h-3 w-3" />
            {enforcement.label}
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Accordion type="single" collapsible>
          <AccordionItem value="rules" className="border-0">
            <AccordionTrigger className="text-sm py-2">
              {policy.rules.length} Rules Configured
            </AccordionTrigger>
            <AccordionContent>
              <div className="space-y-2">
                {policy.rules.map((rule) => (
                  <div
                    key={rule.id}
                    className="flex items-start justify-between rounded-lg border p-3 text-sm"
                  >
                    <div className="space-y-1">
                      <p className="font-medium">If: {rule.condition}</p>
                      <p className="text-muted-foreground">Then: {rule.action}</p>
                    </div>
                    <Badge variant="outline" className={severityColors[rule.severity]}>
                      {rule.severity}
                    </Badge>
                  </div>
                ))}
              </div>
            </AccordionContent>
          </AccordionItem>
        </Accordion>
        <div className="flex items-center justify-between text-xs text-muted-foreground mt-2 pt-2 border-t">
          <span>Updated {format(new Date(policy.updatedAt), "MMM d, yyyy")}</span>
          <span>Created {format(new Date(policy.createdAt), "MMM d, yyyy")}</span>
        </div>
      </CardContent>
    </Card>
  )
}

export default function PoliciesPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [categoryFilter, setCategoryFilter] = useState<string>("all")
  const [showNewPolicyDialog, setShowNewPolicyDialog] = useState(false)

  const handlePolicyCreated = () => {
    // In a real app, this would refetch policies from the API
    // For now, just close the dialog
    console.log("Policy created successfully")
  }

  const filteredPolicies = mockPolicies.filter((policy) => {
    if (categoryFilter !== "all" && policy.category !== categoryFilter) return false
    if (
      searchQuery &&
      !policy.name.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !policy.description.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false
    }
    return true
  })

  const stats = {
    total: mockPolicies.length,
    active: mockPolicies.filter((p) => p.status === "active").length,
    totalRules: mockPolicies.reduce((acc, p) => acc + p.rules.length, 0),
    blocking: mockPolicies.filter((p) => p.enforcementLevel === "block").length,
  }

  return (
    <>
      <Header
        title="Governance Policies"
        description="Manage AI governance rules and compliance policies"
      />
      <main className="flex-1 p-6 space-y-6">
        {/* Stats */}
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Total Policies</p>
                  <p className="text-2xl font-bold">{stats.total}</p>
                </div>
                <Shield className="h-8 w-8 text-muted-foreground" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Active</p>
                  <p className="text-2xl font-bold text-success">{stats.active}</p>
                </div>
                <ShieldCheck className="h-8 w-8 text-success" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Total Rules</p>
                  <p className="text-2xl font-bold">{stats.totalRules}</p>
                </div>
                <Zap className="h-8 w-8 text-warning" />
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Blocking</p>
                  <p className="text-2xl font-bold text-destructive">{stats.blocking}</p>
                </div>
                <ShieldAlert className="h-8 w-8 text-destructive" />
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
                placeholder="Search policies..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-8"
              />
            </div>
            <Select value={categoryFilter} onValueChange={setCategoryFilter}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Category" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Categories</SelectItem>
                <SelectItem value="ethics">Ethics</SelectItem>
                <SelectItem value="compliance">Compliance</SelectItem>
                <SelectItem value="safety">Safety</SelectItem>
                <SelectItem value="quality">Quality</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <Button onClick={() => setShowNewPolicyDialog(true)}>
            <Plus className="mr-2 h-4 w-4" />
            New Policy
          </Button>
        </div>

        {/* Policy Grid */}
        <div className="grid gap-4 lg:grid-cols-2">
          {filteredPolicies.map((policy) => (
            <PolicyCard key={policy.id} policy={policy} />
          ))}
        </div>

        {filteredPolicies.length === 0 && (
          <Card>
            <CardContent className="py-12 text-center">
              <Shield className="mx-auto h-12 w-12 text-muted-foreground" />
              <h3 className="mt-4 text-lg font-semibold">No policies found</h3>
              <p className="mt-2 text-sm text-muted-foreground">
                Try adjusting your search or filter criteria.
              </p>
            </CardContent>
          </Card>
        )}
      </main>
      
      {/* New Policy Dialog */}
      <NewPolicyDialog
        open={showNewPolicyDialog}
        onOpenChange={setShowNewPolicyDialog}
        onPolicyCreated={handlePolicyCreated}
      />
    </>
  )
}
