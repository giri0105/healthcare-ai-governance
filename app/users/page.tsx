"use client"

import { useState, useRef, useEffect } from "react"
import { MessageCircle, Send, Loader2, Bot, User, ThumbsUp, ThumbsDown, TrendingUp, TrendingDown, FileText, Shield, Activity, ExternalLink, Bell, AlertCircle } from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import{ Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Alert, AlertDescription } from "@/components/ui/alert"
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion"
import { toast } from "sonner"

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  timestamp: Date
  metrics?: {
    factuality: number
    factuality_label: string
    confidence: string
    bias_percentage: number
    bias_label: string
    grounded_in_evidence: boolean
  }
  sources?: Array<{
    name: string
    type: string
    relevance: number
    source_url?: string
    excerpt?: string
    category?: string
  }>
  metadata?: any
}

interface Notification {
  id: string
  type: string
  title: string
  message: string
  priority: string
  timestamp: string
}

export default function UsersPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [isConnected, setIsConnected] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // WebSocket connection for real-time notifications
  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket(API_ENDPOINTS.notifications.ws('user123'))
      
      ws.onopen = () => {
        console.log('WebSocket connected')
        setIsConnected(true)
        toast.success('Connected to notification system')
      }
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data)
        console.log('WebSocket message:', data)
        
        if (data.type === 'notification') {
          const notification: Notification = {
            id: Date.now().toString(),
            type: data.notification_type,
            title: data.title,
            message: data.message,
            priority: data.priority,
            timestamp: data.timestamp
          }
          
          setNotifications(prev => [notification, ...prev].slice(0, 10))
          
          // Show toast for high priority notifications
          if (data.priority === 'high' || data.priority === 'critical') {
            toast.error(data.title, {
              description: data.message
            })
          } else {
            toast.info(data.title, {
              description: data.message
            })
          }
        }
      }
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setIsConnected(false)
      }
      
      ws.onclose = () => {
        console.log('WebSocket disconnected')
        setIsConnected(false)
        // Attempt to reconnect after 5 seconds
        setTimeout(connectWebSocket, 5000)
      }
      
      wsRef.current = ws
    }
    
    connectWebSocket()
    
    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [])

  // Add welcome message on mount
  useEffect(() => {
    if (messages.length === 0) {
      setMessages([
        {
          id: "welcome",
          role: "assistant",
          content: "Hello! I'm MediGuard AI 🏥, your specialized Healthcare AI Governance Assistant.\n\nI'm here to help you with:\n\n✅ Healthcare AI compliance & regulations\n✅ HIPAA and patient data protection\n✅ Medical policy interpretation\n✅ AI ethics and bias detection\n✅ Risk assessment and governance\n\nEvery response I provide includes:\n📊 Factuality score (how accurate the information is)\n⚖️ Bias detection metrics\n📚 Source citations from trusted documents\n\nWhat can I help you with today?",
          timestamp: new Date(),
        },
      ])
    }
  }, [])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!input.trim() || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput("")
    setIsLoading(true)
    setError(null)

    try {
      const response = await fetch(API_ENDPOINTS.chatbot.query, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: input }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || "Failed to get response")
      }

      const data = await response.json()

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: data.response,
        timestamp: new Date(),
        metrics: data.metrics,
        sources: data.sources,
        metadata: data.metadata,
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get response")
    } finally {
      setIsLoading(false)
    }
  }

  const handleFeedback = async (messageId: string, rating: number) => {
    try {
      await fetch(API_ENDPOINTS.chatbot.feedback, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message_id: messageId,
          rating,
        }),
      })
    } catch (error) {
      console.error("Failed to submit feedback:", error)
    }
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-primary/10">
                <Shield className="h-6 w-6 text-primary" />
              </div>
              <div>
                <h1 className="text-2xl font-bold">MediGuard AI</h1>
                <p className="text-sm text-muted-foreground">Healthcare Governance Assistant</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <Badge variant="outline" className={isConnected ? "bg-success/10 text-success border-success/20" : "bg-destructive/10 text-destructive border-destructive/20"}>
                <Activity className="h-3 w-3 mr-1" />
                {isConnected ? 'Online' : 'Offline'}
              </Badge>
              {notifications.length > 0 && (
                <div className="relative">
                  <Button variant="ghost" size="icon" className="relative">
                    <Bell className="h-5 w-5" />
                    {notifications.length > 0 && (
                      <span className="absolute -top-1 -right-1 h-5 w-5 rounded-full bg-destructive text-destructive-foreground text-xs flex items-center justify-center">
                        {notifications.length}
                      </span>
                    )}
                  </Button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto p-6">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Info Sidebar */}
          <div className="lg:col-span-1 space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Features</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex items-start gap-2">
                  <TrendingUp className="h-4 w-4 text-success mt-0.5" />
                  <div>
                    <p className="text-sm font-medium">Factuality Score</p>
                    <p className="text-xs text-muted-foreground">Real-time accuracy verification</p>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <TrendingDown className="h-4 w-4 text-warning mt-0.5" />
                  <div>
                    <p className="text-sm font-medium">Bias Detection</p>
                    <p className="text-xs text-muted-foreground">Identifies potential biases</p>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <FileText className="h-4 w-4 text-primary mt-0.5" />
                  <div>
                    <p className="text-sm font-medium">Source Citations</p>
                    <p className="text-xs text-muted-foreground">References trusted documents</p>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Shield className="h-4 w-4 text-blue-500 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium">HIPAA Compliant</p>
                    <p className="text-xs text-muted-foreground">Secure and private</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Quick Tips</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm text-muted-foreground">
                <p>• Ask about healthcare AI regulations</p>
                <p>• Request policy interpretations</p>
                <p>• Check HIPAA compliance</p>
                <p>• Analyze governance risks</p>
                <p>• Get bias assessments</p>
              </CardContent>
            </Card>
          </div>

          {/* Chat Area */}
          <div className="lg:col-span-3">
            <Card className="h-[calc(100vh-180px)] flex flex-col">
              <CardHeader className="border-b">
                <CardTitle>Chat with MediGuard AI</CardTitle>
                <CardDescription>
                  Ask questions about healthcare AI governance, compliance, and best practices
                </CardDescription>
              </CardHeader>
              
              <ScrollArea className="flex-1 p-6">
                <div className="space-y-6">
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex gap-3 ${
                        message.role === "user" ? "justify-end" : "justify-start"
                      }`}
                    >
                      {message.role === "assistant" && (
                        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
                          <Bot className="h-5 w-5 text-primary" />
                        </div>
                      )}
                      
                      <div
                        className={`flex flex-col gap-2 max-w-[85%] ${
                          message.role === "user" ? "items-end" : "items-start"
                        }`}
                      >
                        <div
                          className={`rounded-lg p-4 ${
                            message.role === "user"
                              ? "bg-primary text-primary-foreground"
                              : "bg-muted"
                          }`}
                        >
                          <p className="text-sm whitespace-pre-wrap leading-relaxed">{message.content}</p>
                        </div>

                        {/* Metrics for assistant messages */}
                        {message.role === "assistant" && message.metrics && (
                          <div className="w-full space-y-3">
                            {/* Factuality and Bias Metrics */}
                            <div className="flex flex-wrap gap-2">
                              <Badge
                                variant="outline"
                                className={
                                  message.metrics.factuality >= 80
                                    ? "bg-success/10 text-success border-success/20"
                                    : message.metrics.factuality >= 60
                                    ? "bg-warning/10 text-warning border-warning/20"
                                    : "bg-destructive/10 text-destructive border-destructive/20"
                                }
                              >
                                <TrendingUp className="h-3 w-3 mr-1" />
                                Factuality: {message.metrics.factuality}%
                              </Badge>
                              
                              <Badge
                                variant="outline"
                                className={
                                  message.metrics.bias_percentage < 15
                                    ? "bg-success/10 text-success border-success/20"
                                    : message.metrics.bias_percentage < 30
                                    ? "bg-warning/10 text-warning border-warning/20"
                                    : "bg-destructive/10 text-destructive border-destructive/20"
                                }
                              >
                                <TrendingDown className="h-3 w-3 mr-1" />
                                Bias: {message.metrics.bias_percentage}%
                              </Badge>
                              
                              <Badge variant="outline" className="bg-primary/10 text-primary border-primary/20">
                                Confidence: {message.metrics.confidence}
                              </Badge>
                              
                              {message.metrics.grounded_in_evidence && (
                                <Badge variant="outline" className="bg-success/10 text-success border-success/20">
                                  ✓ Evidence-Based
                                </Badge>
                              )}
                            </div>

                            {/* Data Sources */}
                            {message.sources && message.sources.length > 0 && (
                              <div className="border rounded-lg bg-card">
                                <Accordion type="single" collapsible className="w-full">
                                  <AccordionItem value="sources" className="border-none">
                                    <AccordionTrigger className="px-4 py-3 text-sm hover:no-underline">
                                      <div className="flex items-center gap-2">
                                        <FileText className="h-4 w-4 text-primary" />
                                        <span className="font-medium">
                                          Data Retrieved from {message.sources.length} Source{message.sources.length > 1 ? 's' : ''}
                                        </span>
                                      </div>
                                    </AccordionTrigger>
                                    <AccordionContent className="px-4 pb-4">
                                      <div className="space-y-3">
                                        {message.sources.map((source, idx) => (
                                          <div
                                            key={idx}
                                            className="p-3 bg-muted rounded-md border space-y-2"
                                          >
                                            <div className="flex items-start justify-between gap-2">
                                              <div className="flex items-center gap-2 flex-1">
                                                <FileText className="h-4 w-4 text-primary flex-shrink-0" />
                                                <div className="flex-1 min-w-0">
                                                  <p className="text-sm font-medium truncate">{source.name}</p>
                                                  <div className="flex items-center gap-2 mt-1">
                                                    <Badge variant="outline" className="text-xs capitalize">
                                                      {source.type.replace('_', ' ')}
                                                    </Badge>
                                                    {source.category && (
                                                      <Badge variant="outline" className="text-xs capitalize bg-primary/5">
                                                        {source.category}
                                                      </Badge>
                                                    )}
                                                    <span className="text-xs text-success">
                                                      {source.relevance}% relevant
                                                    </span>
                                                  </div>
                                                </div>
                                              </div>
                                              {source.source_url && source.source_url !== "Internal Database" && (
                                                <a 
                                                  href={source.source_url}
                                                  target="_blank"
                                                  rel="noopener noreferrer"
                                                  className="text-primary hover:text-primary/80 flex-shrink-0"
                                                  title="View source"
                                                >
                                                  <ExternalLink className="h-4 w-4" />
                                                </a>
                                              )}
                                            </div>
                                            {source.excerpt && (
                                              <p className="text-xs text-muted-foreground pl-6 italic border-l-2 border-primary/20">
                                                "{source.excerpt}"
                                              </p>
                                            )}
                                            {source.source_url && (
                                              <p className="text-xs text-primary pl-6">
                                                Source: {source.source_url}
                                              </p>
                                            )}
                                          </div>
                                        ))}
                                      </div>
                                    </AccordionContent>
                                  </AccordionItem>
                                </Accordion>
                              </div>
                            )}
                            
                            {/* Medical Disclaimer */}
                            {message.metadata?.medical_disclaimer && (
                              <Alert className="bg-blue-50 border-blue-200">
                                <AlertCircle className="h-4 w-4 text-blue-600" />
                                <AlertDescription className="text-xs text-blue-800">
                                  <strong>Medical Disclaimer:</strong> {message.metadata.medical_disclaimer}
                                </AlertDescription>
                              </Alert>
                            )}

                            {message.sources && message.sources.length === 0 && (
                              <Alert>
                                <AlertDescription className="text-xs">
                                  ℹ️ This response is based on general knowledge. No specific documents were referenced.
                                </AlertDescription>
                              </Alert>
                            )}

                            {/* Feedback buttons */}
                            <div className="flex gap-2">
                              <Button
                                variant="ghost"
                                size="sm"
                                className="h-8 text-xs"
                                onClick={() => handleFeedback(message.id, 5)}
                              >
                                <ThumbsUp className="h-3 w-3 mr-1" />
                                Helpful
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                className="h-8 text-xs"
                                onClick={() => handleFeedback(message.id, 1)}
                              >
                                <ThumbsDown className="h-3 w-3 mr-1" />
                                Not Helpful
                              </Button>
                            </div>
                          </div>
                        )}

                        <span className="text-xs text-muted-foreground">
                          {message.timestamp.toLocaleTimeString()}
                        </span>
                      </div>

                      {message.role === "user" && (
                        <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary flex items-center justify-center">
                          <User className="h-5 w-5 text-primary-foreground" />
                        </div>
                      )}
                    </div>
                  ))}

                  {isLoading && (
                    <div className="flex gap-3 justify-start">
                      <div className="flex-shrink-0 w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
                        <Bot className="h-5 w-5 text-primary" />
                      </div>
                      <div className="bg-muted rounded-lg p-4 flex items-center gap-2">
                        <Loader2 className="h-4 w-4 animate-spin text-primary" />
                        <span className="text-sm text-muted-foreground">MediGuard AI is thinking...</span>
                      </div>
                    </div>
                  )}

                  <div ref={messagesEndRef} />
                </div>
              </ScrollArea>

              {/* Input Area */}
              <div className="border-t p-4">
                {error && (
                  <Alert variant="destructive" className="mb-4">
                    <AlertDescription>{error}</AlertDescription>
                  </Alert>
                )}

                <form onSubmit={handleSubmit} className="flex gap-2">
                  <Input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask about HIPAA, AI regulations, policy compliance, risk assessment..."
                    disabled={isLoading}
                    className="flex-1"
                  />
                  <Button type="submit" disabled={isLoading || !input.trim()} size="lg">
                    {isLoading ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <>
                        <Send className="h-4 w-4 mr-2" />
                        Send
                      </>
                    )}
                  </Button>
                </form>

                <div className="flex items-center justify-between mt-3">
                  <p className="text-xs text-muted-foreground">
                    🏥 MediGuard AI • Healthcare Governance Assistant
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Factuality verified • Bias detected • Sources cited
                  </p>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </main>
    </div>
  )
}
