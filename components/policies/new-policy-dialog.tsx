"use client"

import { useState } from "react"
import { Upload, FileText, Loader2, CheckCircle2 } from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Alert, AlertDescription } from "@/components/ui/alert"

interface NewPolicyDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  onPolicyCreated?: () => void
}

export function NewPolicyDialog({ open, onOpenChange, onPolicyCreated }: NewPolicyDialogProps) {
  const [isUploading, setIsUploading] = useState(false)
  const [uploadSuccess, setUploadSuccess] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  
  // Form state
  const [policyName, setPolicyName] = useState("")
  const [domain, setDomain] = useState("healthcare")
  const [enforcementLevel, setEnforcementLevel] = useState("advisory")
  const [customRequirements, setCustomRequirements] = useState("")

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      // Validate file type
      const allowedTypes = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "application/msword"
      ]
      
      if (!allowedTypes.includes(file.type) && !file.name.match(/\.(pdf|docx|txt|doc)$/i)) {
        setError("Please upload a PDF, DOCX, or TXT file")
        return
      }
      
      // Validate file size (10MB max)
      if (file.size > 10 * 1024 * 1024) {
        setError("File size must be less than 10MB")
        return
      }
      
      setSelectedFile(file)
      setError(null)
      
      // Auto-populate policy name from filename if empty
      if (!policyName) {
        const name = file.name.replace(/\.[^/.]+$/, "").replace(/[-_]/g, " ")
        setPolicyName(name)
      }
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!selectedFile) {
      setError("Please select a file to upload")
      return
    }
    
    if (!policyName.trim()) {
      setError("Please enter a policy name")
      return
    }
    
    setIsUploading(true)
    setError(null)
    
    try {
      // Create form data
      const formData = new FormData()
      formData.append("file", selectedFile)
      formData.append("name", policyName)
      formData.append("domain", domain)
      formData.append("enforcement_level", enforcementLevel)
      if (customRequirements) {
        formData.append("custom_requirements", customRequirements)
      }
      
      // Upload to backend
      const response = await fetch(API_ENDPOINTS.policies.upload, {
        method: "POST",
        body: formData,
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || "Failed to create policy")
      }
      
      const result = await response.json()
      console.log("Policy created:", result)
      
      setUploadSuccess(true)
      
      // Reset form after 1.5 seconds and close dialog
      setTimeout(() => {
        resetForm()
        onOpenChange(false)
        setUploadSuccess(false)
        onPolicyCreated?.()
      }, 1500)
      
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create policy")
    } finally {
      setIsUploading(false)
    }
  }

  const resetForm = () => {
    setPolicyName("")
    setDomain("healthcare")
    setEnforcementLevel("advisory")
    setCustomRequirements("")
    setSelectedFile(null)
    setError(null)
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[550px]">
        <DialogHeader>
          <DialogTitle>Create New Policy</DialogTitle>
          <DialogDescription>
            Upload a policy document (PDF, DOCX, TXT) to automatically extract and parse governance rules
          </DialogDescription>
        </DialogHeader>
        
        {uploadSuccess ? (
          <div className="py-8 text-center">
            <CheckCircle2 className="mx-auto h-12 w-12 text-success" />
            <h3 className="mt-4 text-lg font-semibold">Policy Created Successfully!</h3>
            <p className="mt-2 text-sm text-muted-foreground">
              Your policy has been parsed, stored, and registered with Watsonx.governance
            </p>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <div className="space-y-4 py-4">
              {/* Policy Name */}
              <div className="space-y-2">
                <Label htmlFor="policy-name">Policy Name *</Label>
                <Input
                  id="policy-name"
                  placeholder="e.g., HIPAA Patient Data Protection"
                  value={policyName}
                  onChange={(e) => setPolicyName(e.target.value)}
                  required
                />
              </div>

              {/* Domain */}
              <div className="space-y-2">
                <Label htmlFor="domain">Domain</Label>
                <Select value={domain} onValueChange={setDomain}>
                  <SelectTrigger id="domain">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="healthcare">Healthcare</SelectItem>
                    <SelectItem value="finance">Finance</SelectItem>
                    <SelectItem value="legal">Legal</SelectItem>
                    <SelectItem value="general">General</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {/* Enforcement Level */}
              <div className="space-y-2">
                <Label htmlFor="enforcement">Enforcement Level</Label>
                <Select value={enforcementLevel} onValueChange={setEnforcementLevel}>
                  <SelectTrigger id="enforcement">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="advisory">Advisory (Warn Only)</SelectItem>
                    <SelectItem value="blocking">Blocking (Enforce)</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {/* File Upload */}
              <div className="space-y-2">
                <Label htmlFor="file-upload">Policy Document *</Label>
                <div className="flex items-center gap-2">
                  <Input
                    id="file-upload"
                    type="file"
                    accept=".pdf,.docx,.txt,.doc"
                    onChange={handleFileChange}
                    className="cursor-pointer"
                    required
                  />
                  <Upload className="h-5 w-5 text-muted-foreground" />
                </div>
                {selectedFile && (
                  <div className="flex items-center gap-2 text-sm text-muted-foreground">
                    <FileText className="h-4 w-4" />
                    <span>{selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)</span>
                  </div>
                )}
                <p className="text-xs text-muted-foreground">
                  Supported: PDF, DOCX, TXT (max 10MB)
                </p>
              </div>

              {/* Custom Requirements */}
              <div className="space-y-2">
                <Label htmlFor="requirements">Custom Requirements (Optional)</Label>
                <Textarea
                  id="requirements"
                  placeholder="Add any custom requirements or notes..."
                  value={customRequirements}
                  onChange={(e) => setCustomRequirements(e.target.value)}
                  rows={3}
                />
              </div>

              {/* Error Messages */}
              {error && (
                <Alert variant="destructive">
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}
            </div>

            <DialogFooter>
              <Button
                type="button"
                variant="outline"
                onClick={() => {
                  resetForm()
                  onOpenChange(false)
                }}
                disabled={isUploading}
              >
                Cancel
              </Button>
              <Button type="submit" disabled={isUploading || !selectedFile}>
                {isUploading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Creating Policy...
                  </>
                ) : (
                  <>
                    <Upload className="mr-2 h-4 w-4" />
                    Create Policy
                  </>
                )}
              </Button>
            </DialogFooter>
          </form>
        )}
      </DialogContent>
    </Dialog>
  )
}
