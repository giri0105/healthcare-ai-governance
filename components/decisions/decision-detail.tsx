"use client"

import { useState } from "react"
import Link from "next/link"
import { formatDistanceToNow, format } from "date-fns"
import {
  ArrowLeft,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Clock,
  FileText,
  Database,
  FlaskConical,
  BookOpen,
  Send,
  MessageSquare,
  ThumbsUp,
  ThumbsDown,
  Cpu,
  Calendar,
  Building2,
  User,
  AlertTriangle,
} from "lucide-react"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Textarea } from "@/components/ui/textarea"
import { Separator } from "@/components/ui/separator"
import { type AIDecision } from "@/lib/mock-data"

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

const sourceTypeIcons = {
  ehr: FileText,
  medical_db: Database,
  clinical_trial: FlaskConical,
  research_paper: BookOpen,
}

const mockInterrogateResponses = [
  {
    question: "Why did you recommend this specific treatment?",
    answer:
      "The treatment recommendation is based on three key factors: (1) The patient's tumor characteristics (ER+/PR+/HER2-) indicate hormone-sensitive cancer that responds well to the recommended regimen, (2) Clinical trial data from NSABP B-27 shows improved outcomes with neoadjuvant chemotherapy for Stage III cases, and (3) The NCCN guidelines explicitly recommend this multimodal approach for similar staging.",
  },
  {
    question: "What are the potential risks?",
    answer:
      "Key risks include: chemotherapy-related side effects (nausea, hair loss, fatigue, immunosuppression), cardiac toxicity from doxorubicin (2-4% risk), peripheral neuropathy from paclitaxel (30-40% incidence), and long-term effects of endocrine therapy. The confidence interval for treatment success is 78-85% based on comparable patient populations.",
  },
]

interface DecisionDetailProps {
  decision: AIDecision
}

export function DecisionDetail({ decision }: DecisionDetailProps) {
  const [interrogateQuery, setInterrogateQuery] = useState("")
  const [interrogateHistory, setInterrogateHistory] = useState<
    { question: string; answer: string }[]
  >([])
  const [isInterrogating, setIsInterrogating] = useState(false)

  const StatusIcon = statusConfig[decision.status].icon

  const handleInterrogate = () => {
    if (!interrogateQuery.trim()) return

    setIsInterrogating(true)
    // Simulate AI response
    setTimeout(() => {
      const mockResponse =
        mockInterrogateResponses[interrogateHistory.length % mockInterrogateResponses.length]
      setInterrogateHistory([
        ...interrogateHistory,
        { question: interrogateQuery, answer: mockResponse.answer },
      ])
      setInterrogateQuery("")
      setIsInterrogating(false)
    }, 1500)
  }

  const getScoreColor = (score: number, type: "factuality" | "bias") => {
    if (type === "factuality") {
      if (score >= 90) return "text-success"
      if (score >= 75) return "text-warning"
      return "text-destructive"
    }
    if (score <= 5) return "text-success"
    if (score <= 10) return "text-warning"
    return "text-destructive"
  }

  const getProgressColor = (score: number, type: "factuality" | "bias") => {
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
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" asChild className="-ml-2">
              <Link href="/decisions">
                <ArrowLeft className="mr-1 h-4 w-4" />
                Back
              </Link>
            </Button>
          </div>
          <h1 className="text-2xl font-bold">{decision.id}</h1>
          <p className="text-muted-foreground">{decision.summary}</p>
        </div>
        <div className="flex items-center gap-2">
          {decision.status === "pending" || decision.status === "flagged" ? (
            <>
              <Button variant="outline">
                <ThumbsDown className="mr-2 h-4 w-4" />
                Reject
              </Button>
              <Button>
                <ThumbsUp className="mr-2 h-4 w-4" />
                Approve
              </Button>
            </>
          ) : (
            <Badge
              variant="outline"
              className={`text-sm ${statusConfig[decision.status].badge}`}
            >
              <StatusIcon className="mr-1 h-4 w-4" />
              {decision.status}
            </Badge>
          )}
        </div>
      </div>

      {/* Metrics Overview */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-2">
              <p className="text-sm text-muted-foreground">Factuality Score</p>
              <div className="flex items-center gap-2">
                <span className={`text-3xl font-bold ${getScoreColor(decision.factualityScore, "factuality")}`}>
                  {decision.factualityScore}%
                </span>
              </div>
              <Progress
                value={decision.factualityScore}
                className="h-2"
                indicatorClassName={getProgressColor(decision.factualityScore, "factuality")}
              />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-2">
              <p className="text-sm text-muted-foreground">Bias Score</p>
              <div className="flex items-center gap-2">
                <span className={`text-3xl font-bold ${getScoreColor(decision.biasScore, "bias")}`}>
                  {decision.biasScore}%
                </span>
              </div>
              <Progress
                value={decision.biasScore * 5}
                className="h-2"
                indicatorClassName={getProgressColor(decision.biasScore, "bias")}
              />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-2">
              <p className="text-sm text-muted-foreground">Confidence Score</p>
              <div className="flex items-center gap-2">
                <span className="text-3xl font-bold">{decision.confidenceScore}%</span>
              </div>
              <Progress value={decision.confidenceScore} className="h-2" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="space-y-2">
              <p className="text-sm text-muted-foreground">Risk Level</p>
              <Badge variant="outline" className={`text-lg ${riskConfig[decision.riskLevel]}`}>
                <AlertTriangle className="mr-1 h-4 w-4" />
                {decision.riskLevel.toUpperCase()}
              </Badge>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>AI Output</CardTitle>
              <CardDescription>Generated medical recommendation</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="rounded-lg bg-muted/50 p-4">
                <p className="text-sm leading-relaxed">{decision.output}</p>
              </div>
            </CardContent>
          </Card>

          <Tabs defaultValue="evidence" className="w-full">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="evidence">Evidence Sources</TabsTrigger>
              <TabsTrigger value="bias">Bias Analysis</TabsTrigger>
              <TabsTrigger value="interrogate">Interrogate AI</TabsTrigger>
            </TabsList>

            <TabsContent value="evidence" className="mt-4">
              <Card>
                <CardHeader>
                  <CardTitle>Supporting Evidence</CardTitle>
                  <CardDescription>
                    Medical sources that influenced this decision
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {decision.evidenceSources.map((source) => {
                    const SourceIcon = sourceTypeIcons[source.type]
                    return (
                      <div
                        key={source.id}
                        className="rounded-lg border p-4 space-y-2"
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex items-center gap-2">
                            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
                              <SourceIcon className="h-4 w-4 text-primary" />
                            </div>
                            <div>
                              <p className="font-medium">{source.title}</p>
                              <p className="text-xs text-muted-foreground capitalize">
                                {source.type.replace("_", " ")}
                              </p>
                            </div>
                          </div>
                          <Badge variant="outline">
                            {source.relevanceScore}% relevance
                          </Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">
                          {source.excerpt}
                        </p>
                        <p className="text-xs text-muted-foreground">
                          Source: {source.citation}
                        </p>
                      </div>
                    )
                  })}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="bias" className="mt-4">
              <Card>
                <CardHeader>
                  <CardTitle>Bias Metrics</CardTitle>
                  <CardDescription>
                    Demographic fairness analysis across categories
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {decision.biasMetrics.map((metric) => (
                    <div key={metric.category} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{metric.category}</span>
                        <div className="flex items-center gap-2">
                          <Badge
                            variant="outline"
                            className={
                              metric.status === "pass"
                                ? "bg-success/10 text-success border-success/20"
                                : metric.status === "warning"
                                  ? "bg-warning/10 text-warning border-warning/20"
                                  : "bg-destructive/10 text-destructive border-destructive/20"
                            }
                          >
                            {metric.status === "pass"
                              ? "Pass"
                              : metric.status === "warning"
                                ? "Warning"
                                : "Fail"}
                          </Badge>
                          <span className="text-sm text-muted-foreground">
                            {metric.value}% (threshold: {metric.benchmark}%)
                          </span>
                        </div>
                      </div>
                      <Progress
                        value={(metric.value / 20) * 100}
                        className="h-2"
                        indicatorClassName={
                          metric.status === "pass"
                            ? "bg-success"
                            : metric.status === "warning"
                              ? "bg-warning"
                              : "bg-destructive"
                        }
                      />
                    </div>
                  ))}
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="interrogate" className="mt-4">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <MessageSquare className="h-5 w-5" />
                    Interrogate AI
                  </CardTitle>
                  <CardDescription>
                    Ask questions about this decision to get meta-explanations
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {interrogateHistory.length > 0 && (
                    <div className="space-y-4 max-h-[300px] overflow-y-auto">
                      {interrogateHistory.map((item, index) => (
                        <div key={index} className="space-y-2">
                          <div className="flex items-start gap-2">
                            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground text-xs">
                              You
                            </div>
                            <div className="rounded-lg bg-muted p-3">
                              <p className="text-sm">{item.question}</p>
                            </div>
                          </div>
                          <div className="flex items-start gap-2">
                            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-secondary text-secondary-foreground text-xs">
                              AI
                            </div>
                            <div className="rounded-lg border p-3">
                              <p className="text-sm">{item.answer}</p>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  <div className="flex gap-2">
                    <Textarea
                      placeholder="Ask why this diagnosis was made, what risks exist, or request clarification..."
                      value={interrogateQuery}
                      onChange={(e) => setInterrogateQuery(e.target.value)}
                      className="min-h-[80px]"
                    />
                  </div>
                  <Button
                    onClick={handleInterrogate}
                    disabled={!interrogateQuery.trim() || isInterrogating}
                    className="w-full"
                  >
                    {isInterrogating ? (
                      "Analyzing..."
                    ) : (
                      <>
                        <Send className="mr-2 h-4 w-4" />
                        Ask AI
                      </>
                    )}
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Decision Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center gap-3">
                <User className="h-4 w-4 text-muted-foreground" />
                <div>
                  <p className="text-sm text-muted-foreground">Patient</p>
                  <p className="font-medium">{decision.patientName}</p>
                  <p className="text-xs text-muted-foreground">{decision.patientId}</p>
                </div>
              </div>
              <Separator />
              <div className="flex items-center gap-3">
                <Building2 className="h-4 w-4 text-muted-foreground" />
                <div>
                  <p className="text-sm text-muted-foreground">Department</p>
                  <p className="font-medium">{decision.department}</p>
                </div>
              </div>
              <Separator />
              <div className="flex items-center gap-3">
                <Cpu className="h-4 w-4 text-muted-foreground" />
                <div>
                  <p className="text-sm text-muted-foreground">Model Version</p>
                  <p className="font-medium">{decision.modelVersion}</p>
                </div>
              </div>
              <Separator />
              <div className="flex items-center gap-3">
                <Calendar className="h-4 w-4 text-muted-foreground" />
                <div>
                  <p className="text-sm text-muted-foreground">Created</p>
                  <p className="font-medium">
                    {format(new Date(decision.createdAt), "PPpp")}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {formatDistanceToNow(new Date(decision.createdAt), {
                      addSuffix: true,
                    })}
                  </p>
                </div>
              </div>
              {decision.reviewedBy && (
                <>
                  <Separator />
                  <div className="flex items-center gap-3">
                    <CheckCircle2 className="h-4 w-4 text-success" />
                    <div>
                      <p className="text-sm text-muted-foreground">Reviewed By</p>
                      <p className="font-medium">{decision.reviewedBy}</p>
                    </div>
                  </div>
                </>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <Button variant="outline" className="w-full justify-start bg-transparent">
                <FileText className="mr-2 h-4 w-4" />
                Export Report
              </Button>
              <Button variant="outline" className="w-full justify-start bg-transparent">
                <MessageSquare className="mr-2 h-4 w-4" />
                Add Comment
              </Button>
              <Button variant="outline" className="w-full justify-start text-destructive bg-transparent">
                <AlertCircle className="mr-2 h-4 w-4" />
                Flag for Review
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
