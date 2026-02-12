"use client"

import { useState, useRef, useEffect } from "react"
import { MessageCircle, Send, Loader2, Bot, User, ThumbsUp, ThumbsDown, TrendingUp, TrendingDown, FileText } from "lucide-react"
import { Header } from "@/components/header"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Alert, AlertDescription } from "@/components/ui/alert"
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion"
import { API_ENDPOINTS } from "@/lib/config"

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
  }>
  metadata?: any
  doctorVerified?: boolean
  approvalStatus?: 'pending' | 'approved' | 'not_required'
  approvalId?: string
}

export default function ChatbotPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [backendStatus, setBackendStatus] = useState<'checking' | 'online' | 'offline'>('checking')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Check backend status on mount with retry logic
  useEffect(() => {
    let retryCount = 0
    const maxRetries = 3
    
    const checkBackend = async () => {
      try {
        console.log(`🔍 Checking backend connection (attempt ${retryCount + 1}/${maxRetries})...`)
        
        const controller = new AbortController()
        const timeoutId = setTimeout(() => controller.abort(), 10000) // Increased to 10 seconds
        
        const response = await fetch(API_ENDPOINTS.chatbot.status, {
          method: "GET",
          signal: controller.signal,
          mode: 'cors',
          credentials: 'include',
          headers: {
            'Accept': 'application/json',
          },
        })
        
        clearTimeout(timeoutId)
        
        console.log(`✅ Backend response: ${response.status} ${response.statusText}`)
        
        if (response.ok) {
          const data = await response.json()
          console.log('✅ Backend data:', data)
          setBackendStatus('online')
          setError(null)
        } else {
          throw new Error(`Backend returned status ${response.status}`)
        }
      } catch (error: any) {
        console.error(`❌ Backend connection error (attempt ${retryCount + 1}):`, error)
        
        if (retryCount < maxRetries - 1) {
          retryCount++
          console.log(`⏳ Retrying in 2 seconds...`)
          setTimeout(checkBackend, 2000)
        } else {
          setBackendStatus('offline')
          const errorMsg = error.name === 'AbortError' 
            ? "⏱️ Backend connection timed out. Please ensure the server is running."
            : `❌ Cannot connect to backend: ${error.message}. Please ensure the server is running.`
          setError(errorMsg)
          console.error('❌ All connection attempts failed:', errorMsg)
        }
      }
    }
    
    checkBackend()
  }, [])

  // Add welcome message on mount
  useEffect(() => {
    if (messages.length === 0 && backendStatus === 'online') {
      setMessages([
        {
          id: "welcome",
          role: "assistant",
          content: "Hello! I'm MediGuard AI 🏥, your specialized Healthcare AI Governance Assistant.\n\nI'm here to help you with:\n\n✅ Healthcare AI compliance & regulations\n✅ HIPAA and patient data protection\n✅ Medical policy interpretation\n✅ AI ethics and bias detection\n✅ Risk assessment and governance\n\nEvery response I provide includes:\n📊 Factuality score (how accurate the information is)\n⚖️ Bias detection metrics\n📚 Source citations from trusted documents\n\nWhat can I help you with today?",
          timestamp: new Date(),
        },
      ])
    }
  }, [backendStatus, messages.length])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!input.trim() || isLoading || backendStatus !== 'online') return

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
      // Add timeout to fetch request (60 seconds)
      const controller = new AbortController()
      const timeoutId = setTimeout(() => controller.abort(), 60000)

      const response = await fetch(API_ENDPOINTS.chatbot.query, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: input }),
        signal: controller.signal,
      })

      clearTimeout(timeoutId)

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new Error(errorData.detail || `Server error: ${response.status}`)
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
        doctorVerified: data.metadata?.doctor_verified || false,
        approvalStatus: data.metadata?.approval_status || 'not_required',
        approvalId: data.metadata?.approval_id,
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (err) {
      if (err instanceof Error) {
        if (err.name === 'AbortError') {
          setError("Request timed out. Please try again.")
        } else if (err.message.includes('Failed to fetch')) {
          setError("Cannot connect to server. Please check if the backend is running.")
        } else {
          setError(err.message)
        }
      } else {
        setError("An unexpected error occurred. Please try again.")
      }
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
    <>
      <Header
        title="MediGuard AI - Healthcare Assistant"
        description="AI-powered medical chatbot with real-time factuality scoring, bias detection, and doctor verification"
      />
      <main className="flex-1 flex flex-col h-[calc(100vh-4rem)] bg-gradient-to-br from-background via-background to-primary/5">
        <div className="flex-1 p-6 overflow-hidden">
          <Card className="h-full flex flex-col shadow-lg border-primary/20 medical-card">
            {/* Backend Status Indicator */}
            {backendStatus !== 'online' && (
              <div className="p-3 bg-warning/10 border-b border-warning/30">
                <div className="flex items-center justify-center gap-3 text-sm">
                  {backendStatus === 'checking' ? (
                    <>
                      <Loader2 className="h-5 w-5 animate-spin text-primary" />
                      <span className="text-primary font-semibold">Connecting to MediGuard AI backend...</span>
                    </>
                  ) : (
                    <>
                      <span className="h-2.5 w-2.5 rounded-full bg-destructive animate-pulse shadow-lg shadow-destructive/50"></span>
                      <span className="text-destructive font-semibold">Backend offline - Start server to use chatbot</span>
                    </>
                  )}
                </div>
              </div>
            )}
            <ScrollArea className="flex-1 p-6">
              <div className="space-y-6 max-w-4xl mx-auto">
                {messages.map((message) => (
                  <div
                    key={message.id}
                    className={`flex gap-3 ${
                      message.role === "user" ? "justify-end" : "justify-start"
                    }`}
                  >
                    {message.role === "assistant" && (
                      <div className="flex-shrink-0 w-9 h-9 rounded-full bg-gradient-to-br from-primary to-primary/80 shadow-md shadow-primary/30 flex items-center justify-center">
                        <Bot className="h-5 w-5 text-primary-foreground" />
                      </div>
                    )}
                    
                    <div
                      className={`flex flex-col gap-2 max-w-[80%] ${
                        message.role === "user" ? "items-end" : "items-start"
                      }`}
                    >
                      <div
                        className={`rounded-2xl p-4 shadow-sm ${
                          message.role === "user"
                            ? "bg-gradient-to-br from-primary to-primary/90 text-primary-foreground"
                            : "bg-card border border-border/50"
                        }`}
                      >
                        <p className="text-sm whitespace-pre-wrap leading-relaxed">{message.content}</p>
                        {message.doctorVerified && (
                          <div className="mt-3 flex items-center gap-2 px-3 py-1.5 rounded-lg bg-success/10 text-xs text-success font-semibold border border-success/20">
                            <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                            </svg>
                            <span>Verified by Doctor</span>
                          </div>
                        )}
                        {message.approvalStatus === 'pending' && (
                          <div className="mt-3 flex items-center gap-2 px-3 py-1.5 rounded-lg bg-warning/10 text-xs text-warning font-semibold border border-warning/20">
                            <Loader2 className="h-3 w-3 animate-spin" />
                            <span>Awaiting doctor approval...</span>
                          </div>
                        )}
                      </div>

                      {/* Metrics for assistant messages */}
                      {message.role === "assistant" && message.metrics && (
                        <div className="w-full space-y-2">
                          <div className="flex flex-wrap gap-2">
                            <Badge
                              variant="outline"
                              className={`font-semibold ${
                                message.metrics.factuality >= 80
                                  ? "bg-success/15 text-success border-success/30"
                                  : "bg-warning/15 text-warning border-warning/30"
                              }`}
                            >
                              <TrendingUp className="h-3 w-3 mr-1.5" />
                              Truth: {message.metrics.factuality}%
                            </Badge>
                            
                            <Badge
                              variant="outline"
                              className={`font-semibold ${
                                message.metrics.bias_percentage < 15
                                  ? "bg-success/15 text-success border-success/30"
                                  : "bg-warning/15 text-warning border-warning/30"
                              }`}
                            >
                              <TrendingDown className="h-3 w-3 mr-1.5" />
                              Bias: {message.metrics.bias_percentage}%
                            </Badge>
                            
                            <Badge variant="outline" className="bg-primary/15 text-primary border-primary/30 font-semibold">
                              Confidence: {message.metrics.confidence}
                            </Badge>
                            
                            {message.metrics.grounded_in_evidence && (
                              <Badge variant="outline" className="bg-success/15 text-success border-success/30 font-semibold">
                                ✓ Evidence-Based
                              </Badge>
                            )}
                          </div>

                          {/* Sources */}
                          {message.sources && message.sources.length > 0 && (
                            <Accordion type="single" collapsible className="w-full">
                              <AccordionItem value="sources" className="border border-primary/20 rounded-lg bg-card">
                                <AccordionTrigger className="px-4 py-2.5 text-xs hover:no-underline hover:bg-primary/5 rounded-t-lg transition-colors">
                                  <div className="flex items-center gap-2 font-semibold text-primary">
                                    <FileText className="h-4 w-4" />
                                    <span>View {message.sources.length} Medical Sources</span>
                                  </div>
                                </AccordionTrigger>
                                <AccordionContent className="px-4 pb-3">
                                  <div className="space-y-2 mt-2">
                                    {message.sources.map((source, idx) => (
                                      <div
                                        key={idx}
                                        className="flex items-center justify-between text-xs p-3 bg-muted/50 rounded-lg border border-border/50 hover:border-primary/30 transition-colors"
                                      >
                                        <div className="flex items-center gap-2">
                                          <FileText className="h-3.5 w-3.5 text-primary" />
                                          <span className="font-semibold text-foreground">{source.name}</span>
                                          <Badge variant="secondary" className="text-xs font-medium">
                                            {source.type}
                                          </Badge>
                                        </div>
                                        {source.relevance > 0 && (
                                          <span className="text-muted-foreground">
                                            {source.relevance}% relevant
                                          </span>
                                        )}
                                      </div>
                                    ))}
                                  </div>
                                </AccordionContent>
                              </AccordionItem>
                            </Accordion>
                          )}

                          {/* Feedback buttons */}
                          <div className="flex gap-2">
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 text-xs"
                              onClick={() => handleFeedback(message.id, 5)}
                            >
                              <ThumbsUp className="h-3 w-3 mr-1" />
                              Helpful
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 text-xs"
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
                      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary flex items-center justify-center">
                        <User className="h-5 w-5 text-primary-foreground" />
                      </div>
                    )}
                  </div>
                ))}

                {isLoading && (
                  <div className="flex gap-3 justify-start">
                    <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                      <Bot className="h-5 w-5 text-primary" />
                    </div>
                    <div className="bg-muted rounded-lg p-4">
                      <Loader2 className="h-5 w-5 animate-spin text-muted-foreground" />
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>
            </ScrollArea>

            {/* Input Area */}
            <div className="border-t border-border/50 p-4 bg-gradient-to-br from-background to-primary/5">
              <div className="max-w-4xl mx-auto">
                {error && (
                  <Alert variant="destructive" className="mb-4 border-destructive/50 bg-destructive/10">
                    <AlertDescription className="font-medium">{error}</AlertDescription>
                  </Alert>
                )}

                <form onSubmit={handleSubmit} className="flex gap-3">
                  <Input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder={
                      backendStatus === 'offline' 
                        ? "Backend server is offline. Please start the server first." 
                        : "Ask a question about healthcare AI, policies, or medical information..."
                    }
                    disabled={isLoading || backendStatus !== 'online'}
                    className="flex-1 border-primary/30 focus-visible:border-primary focus-visible:ring-primary/20 h-11 rounded-xl shadow-sm"
                  />
                  <Button 
                    type="submit" 
                    disabled={isLoading || !input.trim() || backendStatus !== 'online'}
                    className="h-11 px-6 rounded-xl bg-gradient-to-br from-primary to-primary/90 hover:from-primary/90 hover:to-primary shadow-md shadow-primary/20 font-semibold"
                  >
                    {isLoading ? (
                      <Loader2 className="h-5 w-5 animate-spin" />
                    ) : (
                      <Send className="h-5 w-5" />
                    )}
                  </Button>
                </form>

                <p className="text-xs text-muted-foreground mt-3 text-center font-medium">
                  🏥 MediGuard AI • Advanced healthcare governance assistant with factuality verification and bias detection
                </p>
              </div>
            </div>
          </Card>
        </div>
      </main>
    </>
  )
}
