"""Test CORS configuration from browser perspective"""
import requests

# Test OPTIONS pre-flight request
print("Testing CORS pre-flight (OPTIONS)...")
response = requests.options(
    "http://localhost:8000/api/chatbot/status",
    headers={
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "content-type"
    }
)
print(f"Status: {response.status_code}")
print(f"Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin', 'NOT SET')}")
print(f"Access-Control-Allow-Methods: {response.headers.get('access-control-allow-methods', 'NOT SET')}")
print(f"Access-Control-Allow-Credentials: {response.headers.get('access-control-allow-credentials', 'NOT SET')}")
print()

# Test actual GET request
print("Testing actual GET request...")
response = requests.get(
    "http://localhost:8000/api/chatbot/status",
    headers={"Origin": "http://localhost:3000"}
)
print(f"Status: {response.status_code}")
print(f"Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin', 'NOT SET')}")
if response.status_code == 200:
    data = response.json()
    print(f"Backend status: {data.get('status')}")
    print(f"Model: {data.get('model')}")
else:
    print(f"Error: {response.text}")
