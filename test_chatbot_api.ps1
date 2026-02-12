# Test Chatbot API
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Testing MediGuard AI Chatbot API" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Test 1: Health Check
Write-Host "1. Testing Health Endpoint..." -ForegroundColor Yellow
$health = curl.exe -s http://localhost:8000/health | ConvertFrom-Json
Write-Host "   Status: $($health.status)" -ForegroundColor Green
Write-Host "   Version: $($health.version)`n" -ForegroundColor Green

# Test 2: Chatbot Status
Write-Host "2. Testing Chatbot Status..." -ForegroundColor Yellow
$status = curl.exe -s http://localhost:8000/api/chatbot/status | ConvertFrom-Json
Write-Host "   Operational: $($status.status)" -ForegroundColor Green
Write-Host "   Gemini Configured: $($status.gemini_configured)" -ForegroundColor Green
Write-Host "   Model: $($status.model)" -ForegroundColor Green
Write-Host "   Features: RAG=$($status.features.rag_enabled), Bias Detection=$($status.features.bias_detection)`n" -ForegroundColor Green

# Test 3: Send Test Query
Write-Host "3. Testing Chatbot Query..." -ForegroundColor Yellow
Write-Host "   Sending query: 'What is HIPAA?'`n" -ForegroundColor Gray

$body = @{
    query = "What is HIPAA?"
} | ConvertTo-Json

$response = curl.exe -s -X POST http://localhost:8000/api/chatbot/query `
    -H "Content-Type: application/json" `
    -d $body | ConvertFrom-Json

if ($response.response) {
    Write-Host "   ✅ Response received!" -ForegroundColor Green
    Write-Host "   Response (first 200 chars): $($response.response.Substring(0, [Math]::Min(200, $response.response.Length)))..." -ForegroundColor Cyan
    Write-Host "`n   📊 Metrics:" -ForegroundColor Yellow
    Write-Host "   - Factuality: $($response.metrics.factuality)% ($($response.metrics.factuality_label))" -ForegroundColor Cyan
    Write-Host "   - Bias: $($response.metrics.bias_percentage)% ($($response.metrics.bias_label))" -ForegroundColor Cyan
    Write-Host "   - Confidence: $($response.metrics.confidence)" -ForegroundColor Cyan
    Write-Host "`n   📚 Sources found: $($response.sources.Count)" -ForegroundColor Yellow
} else {
    Write-Host "   ❌ No response received" -ForegroundColor Red
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "✅ All tests completed!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan
