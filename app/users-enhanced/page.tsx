"use client"

import { useState, useRef, useEffect } from "react"
import { 
  MessageCircle, Send, Loader2, Bot, User, FileText, ExternalLink, Bell, AlertCircle,
  Maximize2, Minimize2, X, UserCircle, Weight, Calendar
} from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"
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
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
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
    authoritative_sources?: number
  }
  sources?: Array<{
    name: string
    type: string
    relevance: number
    source_url?: string
    excerpt?: string
    category?: string
  }>
  medications?: Array<any>
  dosage_recommendations?: Array<any>
  metadata?: any
  approval_id?: string
  status?: string
}

interface PatientInfo {
  age: number | null
  gender: string
  weight_kg: number | null
}

export default function EnhancedChatbotPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isFullScreen, setIsFullScreen] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [notifications, setNotifications] = useState<any[]>([])
  
  // Patient demographic info for dosage calculation
  const [showDemographicsDialog, setShowDemographicsDialog] = useState(false)
  const [patientInfo, setPatientInfo] = useState<PatientInfo>({
    age: null,
    gender: "",
    weight_kg: null
  })
  
  // Pending approvals tracking
  const [pendingApprovals, setPendingApprovals] = useState<Set<string>>(new Set())
  
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Load chat history from localStorage on mount
  useEffect(() => {
    const savedMessages = localStorage.getItem('mediguard_chat_history')
    if (savedMessages) {
      try {
        const parsed = JSON.parse(savedMessages)
        setMessages(parsed.map((m: any) => ({
          ...m,
          timestamp: new Date(m.timestamp)
        })))
      } catch (e) {
        console.error('Failed to load chat history:', e)
      }
    } else {
      // Welcome message
      setMessages([{
        id: "welcome",
        role: "assistant",
        content: "Hello! I'm MediGuard AI 🏥\n\nI can help you with:\n✅ Medication recommendations\n✅ Dosage advice (based on age, gender, weight)\n✅ Healthcare AI governance\n✅ HIPAA compliance\n\n**For medication queries:** I'll ask for your age, gender, and weight to calculate personalized dosage. All medication responses require doctor approval before being shown to you.\n\nWhat can I help you with today?",
        timestamp: new Date(),
      }])
    }
    
    // Load patient info from localStorage
    const savedPatientInfo = localStorage.getItem('mediguard_patient_info')
    if (savedPatientInfo) {
      try {
        setPatientInfo(JSON.parse(savedPatientInfo))
      } catch (e) {
        console.error('Failed to load patient info:', e)
      }
    }
  }, [])

  // Save chat history to localStorage whenever messages change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem('mediguard_chat_history', JSON.stringify(messages))
    }
  }, [messages])

  // Save patient info to localStorage
  useEffect(() => {
    if (patientInfo.age || patientInfo.gender || patientInfo.weight_kg) {
      localStorage.setItem('mediguard_patient_info', JSON.stringify(patientInfo))
    }
  }, [patientInfo])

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
          const notification = {
            id: Date.now().toString(),
            ...data
          }
          
          setNotifications(prev => [notification, ...prev].slice(0, 10))
          
          // Check if it's an approval notification
          if (data.notification_type === 'response_approved') {
            const approvalId = data.metadata?.approval_id
            if (approvalId && pendingApprovals.has(approvalId)) {
              toast.success('Doctor approved your medication query!', {
                description: 'The response is now being loaded...'
              })
              // Fetch the approved response
              fetchApprovedResponse(approvalId)
            }
          } else if (data.priority === 'high') {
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
  }, [pendingApprovals])

  // Poll for approval status
  const fetchApprovedResponse = async (approvalId: string) => {
    try {
      const response = await fetch(API_ENDPOINTS.doctor.approvalStatus(approvalId))
      const data = await response.json()
      
      if (data.success && data.data.status === 'approved') {
        // Remove from pending
        setPendingApprovals(prev => {
          const newSet = new Set(prev)
          newSet.delete(approvalId)
          return newSet
        })
        
        // Update the message in the chat
        setMessages(prev => prev.map(msg => {
          if (msg.approval_id === approvalId) {
            return {
              ...msg,
              status: 'approved',
              content: '✅ Doctor approved! Response available above.'
            }
          }
          return msg
        }))
      }
    } catch (error) {
      console.error('Failed to fetch approval status:', error)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!input.trim() || isLoading) return

    // Detect if query is about medications
    const isMedicationQuery = /medication|medicine|drug|prescription|pill|tablet|dosage|dose|treatment|remedy/i.test(input)
    
    // If medication query and missing patient info, show dialog
    if (isMedicationQuery && (!patientInfo.age || !patientInfo.gender || !patientInfo.weight_kg)) {
      setShowDemographicsDialog(true)
      return
    }

    await sendQuery(input)
  }

  const sendQuery = async (queryText: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: queryText,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput("")
    setIsLoading(true)
    setError(null)

    try {
      // Use enhanced endpoint with patient info
      const endpoint = API_ENDPOINTS.chatbot.queryWithPatientInfo
      
      const requestBody: any = { 
        query: queryText,
        patient_id: "user123"
      }
      
      // Add patient demographics if available
      if (patientInfo.age) requestBody.age = patientInfo.age
      if (patientInfo.gender) requestBody.gender = patientInfo.gender
      if (patientInfo.weight_kg) requestBody.weight_kg = patientInfo.weight_kg
      
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || "Failed to get response")
      }

      const data = await response.json()

      if (data.status === "pending_approval") {
        // Add pending approval message
        const pendingMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: "assistant",
          content: data.temporary_response,
          timestamp: new Date(),
          metrics: data.metrics,
          sources: data.sources,
          metadata: data.metadata,
          approval_id: data.approval_id,
          status: "pending_approval"
        }
        
        setMessages((prev) => [...prev, pendingMessage])
        setPendingApprovals(prev => new Set(prev).add(data.approval_id))
        
        toast.info('Waiting for doctor approval...', {
          description: `Your medication query will be reviewed within ${data.metadata?.estimated_wait_time || '2-5 minutes'}`
        })
        
        // If missing patient info, show what's needed
        if (data.requires_patient_info && data.missing_info?.length > 0) {
          toast.warning('Additional information needed', {
            description: `For accurate dosage: ${data.missing_info.join(', ')}`
          })
        }
      } else {
        // Regular response
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: "assistant",
          content: data.response,
          timestamp: new Date(),
          metrics: data.metrics,
          sources: data.sources,
          medications: data.medications,
          dosage_recommendations: data.dosage_recommendations,
          metadata: data.metadata,
        }

        setMessages((prev) => [...prev, assistantMessage])
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get response")
      toast.error('Error', {
        description: err instanceof Error ? err.message : "Failed to get response"
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleDemographicsSubmit = () => {
    if (!patientInfo.age || !patientInfo.gender || !patientInfo.weight_kg) {
      toast.error('Please fill all fields')
      return
    }
    
    setShowDemographicsDialog(false)
    toast.success('Patient information saved')
    
    // Now send the query
   if (input.trim()) {
      sendQuery(input)
    }
  }

  const clearChatHistory = () => {
    setMessages([{
      id: "welcome",
      role: "assistant",
      content: "Chat history cleared. How can I help you today?",
      timestamp: new Date(),
    }])
    localStorage.removeItem('mediguard_chat_history')
    toast.success('Chat history cleared')
  }

  const toggleFullScreen = () => {
    setIsFullScreen(!isFullScreen)
    toast.info(isFullScreen ? 'Exited full screen' : 'Entered full screen')
  }

  return (
    <div className={`${isFullScreen ? 'fixed inset-0 z-50 bg-background' : 'container mx-auto p-4'}`}>
      <Card className={`${isFullScreen ? 'h-full border-0' : ''}`}>
        <CardHeader className="border-b">
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="flex items-center gap-2">
                <Bot className="h-6 w-6 text-primary" />
                MediGuard AI - Medication Assistant
                {isConnected && (
                  <Badge variant="outline" className="bg-green-500/10 text-green-700 border-green-500/20">
                    <div className="mr-1.5 h-2 w-2 rounded-full bg-green-500" />
                    Online
                  </Badge>
                )}
              </CardTitle>
              <CardDescription>
                Personalized medication recommendations with doctor approval
              </CardDescription>
            </div>
            
            <div className="flex items-center gap-2">
              {/* Patient Info Badge */}
              {(patientInfo.age || patientInfo.gender || patientInfo.weight_kg) && (
                <Badge variant="secondary" className="cursor-pointer" onClick={() => setShowDemographicsDialog(true)}>
                  <UserCircle className="mr-1 h-3 w-3" />
                  {patientInfo.age}y {patientInfo.gender} {patientInfo.weight_kg}kg
                </Badge>
              )}
              
              {/* Notification Bell */}
              {notifications.length > 0 && (
                <Button variant="outline" size="icon" className="relative">
                 <Bell className="h-5 w-5" />
                  <Badge 
                    variant="destructive" 
                    className="absolute -top-1 -right-1 h-5 w-5 rounded-full p-0 flex items-center justify-center text-[10px]"
                  >
                    {notifications.length}
                  </Badge>
                </Button>
              )}
              
              {/* Clear History */}
              <Button variant="outline" size="sm" onClick={clearChatHistory}>
                Clear History
              </Button>
              
              {/* Full Screen Toggle */}
              <Button variant="outline" size="icon" onClick={toggleFullScreen}>
                {isFullScreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
              </Button>
              
              {isFullScreen && (
                <Button variant="ghost" size="icon" onClick={() => setIsFullScreen(false)}>
                  <X className="h-4 w-4" />
                </Button>
              )}
            </div>
          </div>
        </CardHeader>

        <CardContent className="p-0">
          <ScrollArea className={`${isFullScreen ? 'h-[calc(100vh-200px)]' : 'h-[600px]'} p-4`}>
            <div className="space-y-4">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex gap-3 ${message.role === "user" ? "justify-end" : "justify-start"}`}
                >
                  {message.role === "assistant" && (
                    <div className="flex h-8 w-8 shrink-0 select-none items-center justify-center rounded-md border bg-primary text-primary-foreground">
                      <Bot className="h-4 w-4" />
                    </div>
                  )}
                  
                  <div className={`flex flex-col gap-2 ${message.role === "user" ? "max-w-[80%]" : "max-w-[90%]"}`}>
                    <div
                      className={`rounded-lg px-4 py-3 ${
                        message.role === "user"
                          ? "bg-primary text-primary-foreground"
                          : "bg-muted"
                      }`}
                    >
                      <p className="whitespace-pre-wrap text-sm">{message.content}</p>
                      
                      {/* Pending Approval Status */}
                      {message.status === "pending_approval" && (
                        <Alert className="mt-3 bg-yellow-50 border-yellow-200">
                          <AlertCircle className="h-4 w-4 text-yellow-600" />
                          <AlertDescription className="text-yellow-800">
                            ⏳ Waiting for doctor's approval... (Approval ID: {message.approval_id?.slice(0, 8)})
                          </AlertDescription>
                        </Alert>
                      )}
                    </div>

                    {/* Metrics */}
                    {message.metrics && (
                      <div className="flex flex-wrap gap-2">
                        <Badge variant={message.metrics.factuality >= 80 ? "default" : "secondary"}>
                          Factuality: {message.metrics.factuality}%
                        </Badge>
                        <Badge variant="outline">
                          Bias: {message.metrics.bias_percentage}%
                        </Badge>
                        <Badge variant="outline">
                          {message.metrics.confidence}confidence
                        </Badge>
                        {message.metrics.grounded_in_evidence && (
                          <Badge variant="default" className="bg-green-600">
                            ✓ Evidence-Based
                          </Badge>
                        )}
                        {message.metrics.authoritative_sources && message.metrics.authoritative_sources > 0 && (
                          <Badge variant="default" className="bg-blue-600">
                            {message.metrics.authoritative_sources} Authoritative Sources
                          </Badge>
                        )}
                      </div>
                    )}

                    {/* Medications */}
                    {message.medications && message.medications.length > 0 && (
                      <div className="space-y-2">
                        <p className="text-sm font-semibold">💊 Recommended Medications:</p>
                        {message.medications.map((med, idx) => (
                          <Card key={idx} className="p-3">
                            <div className="flex items-start justify-between">
                              <div>
                                <p className="font-medium">{med.name || med.generic_name}</p>
                                {med.brand_names && (
                                  <p className="text-xs text-muted-foreground">
                                    Brand names: {med.brand_names.join(', ')}
                                  </p>
                                )}
                                <p className="text-sm mt-1">{med.description}</p>
                                {med.dosage_info && (
                                  <p className="text-sm text-primary mt-1">
                                    <strong>Dosage:</strong> {med.dosage_info}
                                  </p>
                                )}
                                {med.precautions && (
                                  <Alert className="mt-2">
                                    <AlertDescription className="text-xs">
                                      ⚠️ {med.precautions}
                                    </AlertDescription>
                                  </Alert>
                                )}
                              </div>
                              <Badge variant="outline" className="ml-2">
                                {med.factuality}% Accurate
                              </Badge>
                            </div>
                            {med.source_url && (
                              <a 
                                href={med.source_url} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-xs text-primary flex items-center gap-1 mt-2"
                              >
                                <ExternalLink className="h-3 w-3" />
                                {med.source}
                              </a>
                            )}
                          </Card>
                        ))}
                      </div>
                    )}

                    {/* Dosage Recommendations */}
                    {message.dosage_recommendations && message.dosage_recommendations.length > 0 && (
                      <div className="space-y-2">
                        <p className="text-sm font-semibold">💉 Personalized Dosage Recommendations:</p>
                        {message.dosage_recommendations.map((dosage, idx) => (
                          <Card key={idx} className="p-3 bg-blue-50 border-blue-200">
                            <p className="font-medium text-blue-900">{dosage.medication}</p>
                            <p className="text-sm mt-1">
                              <strong>Recommended Dose:</strong> {dosage.recommended_dosage}
                            </p>
                            <p className="text-sm">
<strong>Frequency:</strong> {dosage.frequency}
                            </p>
                            <p className="text-sm">
                              <strong>Max Daily:</strong> {dosage.max_daily_dose}
                            </p>
                            {dosage.special_considerations && dosage.special_considerations.length > 0 && (
                              <div className="mt-2">
                                <p className="text-xs font-semibold">Special Considerations:</p>
                                <ul className="text-xs list-disc list-inside">
                                  {dosage.special_considerations.map((note: string, i: number) => (
                                    <li key={i}>{note}</li>
                                  ))}
                                </ul>
                              </div>
                            )}
                            {dosage.requires_doctor_approval && (
                              <Badge variant="destructive" className="mt-2">
                                ⚠️ Requires Doctor Approval
                              </Badge>
                            )}
                          </Card>
                        ))}
                      </div>
                    )}

                    {/* Sources */}
                    {message.sources && message.sources.length > 0 && (
                      <Accordion type="single" collapsible className="w-full">
                        <AccordionItem value="sources">
                          <AccordionTrigger className="text-sm">
                            📚 View {message.sources.length} Sources
                          </AccordionTrigger>
                          <AccordionContent>
                            <div className="space-y-2">
                              {message.sources.map((source, idx) => (
                                <div
                                  key={idx}
                                  className="rounded-lg border p-3 bg-card"
                                >
                                  <div className="flex items-start gap-2">
                                    <FileText className="h-4 w-4 shrink-0 mt-0.5" />
                                    <div className="flex-1 space-y-1">
                                      <div className="flex items-center justify-between">
                                        <p className="text-sm font-medium">{source.name}</p>
                                        {source.source_url && source.source_url !== "Internal Database" && (
                                          <a
                                            href={source.source_url}
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="text-primary hover:underline"
                                          >
                                            <ExternalLink className="h-3 w-3" />
                                          </a>
                                        )}
                                      </div>
                                      <div className="flex gap-2 flex-wrap">
                                        <Badge variant="outline" className="text-xs">
                                          {source.type}
                                        </Badge>
                                        {source.category && (
                                          <Badge variant="secondary" className="text-xs capitalize">
                                            {source.category}
                                          </Badge>
                                        )}
                                        <Badge variant="outline" className="text-xs text-green-600">
                                          {source.relevance}% relevant
                                        </Badge>
                                      </div>
                                      {source.excerpt && (
                                        <p className="text-xs italic border-l-2 pl-2 text-muted-foreground mt-2">
                                          {source.excerpt}
                                        </p>
                                      )}
                                      {source.source_url && source.source_url !== "Internal Database" && (
                                        <p className="text-xs text-primary mt-1">
                                          Source: {source.source_url}
                                        </p>
                                      )}
                                    </div>
                                  </div>
                                </div>
                              ))}
                            </div>
                          </AccordionContent>
                        </AccordionItem>
                      </Accordion>
                    )}

                    {/* Medical Disclaimer */}
                    {message.metadata?.medical_disclaimer && (
                      <Alert className="bg-blue-50 border-blue-200">
                        <AlertCircle className="h-4 w-4 text-blue-600" />
                        <AlertDescription className="text-xs text-blue-800">
                          {message.metadata.medical_disclaimer}
                        </AlertDescription>
                      </Alert>
                    )}
                  </div>

                  {message.role === "user" && (
                    <div className="flex h-8 w-8 shrink-0 select-none items-center justify-center rounded-md border bg-muted">
                      <User className="h-4 w-4" />
                    </div>
                  )}
                </div>
              ))}

              {isLoading && (
                <div className="flex gap-3 justify-start">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border bg-primary text-primary-foreground">
                    <Bot className="h-4 w-4" />
                  </div>
                  <div className="flex items-center gap-2 rounded-lg bg-muted px-4 py-3">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span className="text-sm text-muted-foreground">
                      MediGuard AI is thinking...
                    </span>
                  </div>
                </div>
              )}

              {error && (
                <Alert variant="destructive">
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>

          <div className="border-t p-4">
            <form onSubmit={handleSubmit} className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about medications, dosages, or healthcare compliance..."
                disabled={isLoading}
                className="flex-1"
              />
              <Button type="button" variant="outline" onClick={() => setShowDemographicsDialog(true)}>
                <UserCircle className="h-4 w-4" />
              </Button>
              <Button type="submit" disabled={isLoading || !input.trim()}>
                {isLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Send className="h-4 w-4" />
                )}
              </Button>
            </form>
          </div>
        </CardContent>
      </Card>

      {/* Patient Demographics Dialog */}
      <Dialog open={showDemographicsDialog} onOpenChange={setShowDemographicsDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Patient Information</DialogTitle>
            <DialogDescription>
              For accurate dosage recommendations, please provide your demographics
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="age">Age (years)</Label>
              <Input
                id="age"
                type="number"
                value={patientInfo.age || ""}
                onChange={(e) => setPatientInfo({...patientInfo, age: parseInt(e.target.value) || null})}
                placeholder="25"
              />
            </div>
            <div>
              <Label htmlFor="gender">Gender</Label>
              <Select value={patientInfo.gender} onValueChange={(value) => setPatientInfo({...patientInfo, gender: value})}>
                <SelectTrigger>
                  <SelectValue placeholder="Select gender" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="male">Male</SelectItem>
                  <SelectItem value="female">Female</SelectItem>
                  <SelectItem value="other">Other</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label htmlFor="weight">Weight (kg)</Label>
              <Input
                id="weight"
                type="number"
                step="0.1"
                value={patientInfo.weight_kg || ""}
                onChange={(e) => setPatientInfo({...patientInfo, weight_kg: parseFloat(e.target.value) || null})}
                placeholder="70"
              />
            </div>
            <Button onClick={handleDemographicsSubmit} className="w-full">
              Save & Continue
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  )
}
