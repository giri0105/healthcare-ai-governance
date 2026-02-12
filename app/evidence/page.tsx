"use client"

import { useState } from "react"
import {
  FileText,
  Database,
  FlaskConical,
  BookOpen,
  Search,
  ExternalLink,
  Filter,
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
import { mockDecisions } from "@/lib/mock-data"

const sourceTypeIcons = {
  ehr: FileText,
  medical_db: Database,
  clinical_trial: FlaskConical,
  research_paper: BookOpen,
}

const sourceTypeLabels = {
  ehr: "Electronic Health Record",
  medical_db: "Medical Database",
  clinical_trial: "Clinical Trial",
  research_paper: "Research Paper",
}

// Aggregate all evidence sources from decisions
const allEvidenceSources = mockDecisions.flatMap((decision) =>
  decision.evidenceSources.map((source) => ({
    ...source,
    decisionId: decision.id,
    patientId: decision.patientId,
  }))
)

export default function EvidencePage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [typeFilter, setTypeFilter] = useState<string>("all")

  const filteredSources = allEvidenceSources.filter((source) => {
    if (typeFilter !== "all" && source.type !== typeFilter) return false
    if (
      searchQuery &&
      !source.title.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !source.excerpt.toLowerCase().includes(searchQuery.toLowerCase()) &&
      !source.citation.toLowerCase().includes(searchQuery.toLowerCase())
    ) {
      return false
    }
    return true
  })

  const sourceStats = {
    ehr: allEvidenceSources.filter((s) => s.type === "ehr").length,
    medical_db: allEvidenceSources.filter((s) => s.type === "medical_db").length,
    clinical_trial: allEvidenceSources.filter((s) => s.type === "clinical_trial").length,
    research_paper: allEvidenceSources.filter((s) => s.type === "research_paper").length,
  }

  return (
    <>
      <Header
        title="Evidence Viewer"
        description="Browse and search all medical evidence sources used in AI decisions"
      />
      <main className="flex-1 p-6 space-y-6">
        {/* Stats Cards */}
        <div className="grid gap-4 md:grid-cols-4">
          {(Object.keys(sourceStats) as Array<keyof typeof sourceStats>).map((type) => {
            const Icon = sourceTypeIcons[type]
            return (
              <Card key={type}>
                <CardContent className="pt-6">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                      <Icon className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="text-2xl font-bold">{sourceStats[type]}</p>
                      <p className="text-sm text-muted-foreground">
                        {sourceTypeLabels[type]}
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>

        {/* Filters */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-1 items-center gap-2">
            <div className="relative flex-1 max-w-md">
              <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search evidence sources..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-8"
              />
            </div>
            <Filter className="h-4 w-4 text-muted-foreground" />
          </div>
          <Select value={typeFilter} onValueChange={setTypeFilter}>
            <SelectTrigger className="w-[180px]">
              <SelectValue placeholder="Source Type" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Sources</SelectItem>
              <SelectItem value="ehr">EHR Records</SelectItem>
              <SelectItem value="medical_db">Medical Databases</SelectItem>
              <SelectItem value="clinical_trial">Clinical Trials</SelectItem>
              <SelectItem value="research_paper">Research Papers</SelectItem>
            </SelectContent>
          </Select>
        </div>

        {/* Evidence Grid */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {filteredSources.map((source, index) => {
            const Icon = sourceTypeIcons[source.type]
            return (
              <Card key={`${source.id}-${index}`} className="flex flex-col">
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                      <Icon className="h-5 w-5 text-primary" />
                    </div>
                    <Badge variant="outline">{source.relevanceScore}% match</Badge>
                  </div>
                  <CardTitle className="text-base">{source.title}</CardTitle>
                  <CardDescription className="capitalize">
                    {sourceTypeLabels[source.type]}
                  </CardDescription>
                </CardHeader>
                <CardContent className="flex-1 flex flex-col">
                  <p className="text-sm text-muted-foreground flex-1 line-clamp-3">
                    {source.excerpt}
                  </p>
                  <div className="mt-4 space-y-2">
                    <p className="text-xs text-muted-foreground">
                      <span className="font-medium">Citation:</span> {source.citation}
                    </p>
                    <div className="flex items-center justify-between">
                      <Badge variant="secondary" className="text-xs">
                        {source.decisionId}
                      </Badge>
                      <Button variant="ghost" size="sm">
                        <ExternalLink className="mr-1 h-3 w-3" />
                        View
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>

        {filteredSources.length === 0 && (
          <Card>
            <CardContent className="py-12 text-center">
              <Database className="mx-auto h-12 w-12 text-muted-foreground" />
              <h3 className="mt-4 text-lg font-semibold">No evidence found</h3>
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
