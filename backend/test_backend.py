import requests

try:
    r = requests.post('http://localhost:8000/api/chatbot/query', 
                     json={'query': 'test'}, 
                     timeout=10)
    print(f'✅ Backend responding: {r.status_code}')
    if r.status_code == 200:
        print(f'   Response: {r.json().get("response", "")[:100]}')
except requests.exceptions.ConnectionError as e:
    print(f'❌ Connection Error: Backend not reachable - {e}')
except requests.exceptions.Timeout as e:
    print(f'❌ Timeout Error: Backend too slow - {e}')
except Exception as e:
    print(f'❌ Backend error: {e}')
