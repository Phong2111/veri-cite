import urllib.request
import json
import fitz  # PyMuPDF

def _make_minimal_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 100), "References\n[1] A. Einstein, Ann. Phys. 17, 891 (1905).")
    return doc.tobytes()

# 1. Login
req = urllib.request.Request(
    'http://localhost:8000/api/v1/auth/login',
    data=json.dumps({'email': 'phong.vo@university.edu', 'password': 'password123'}).encode(),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req) as resp:
    token = json.loads(resp.read().decode())['access_token']

print('Logged in, got token.')

# 2. Upload async
boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
pdf_data = _make_minimal_pdf()
body = (
    f'--{boundary}\r\n'
    f'Content-Disposition: form-data; name="file"; filename="test.pdf"\r\n'
    f'Content-Type: application/pdf\r\n\r\n'
).encode() + pdf_data + f'\r\n--{boundary}--\r\n'.encode()

req = urllib.request.Request(
    'http://localhost:8000/api/v1/documents/upload-async',
    data=body,
    headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}',
        'Authorization': f'Bearer {token}'
    }
)
with urllib.request.urlopen(req) as resp:
    job = json.loads(resp.read().decode())
    job_id = job['job_id']
    print('Created async job:', job_id)

# 3. Stream SSE events with ?token= query parameter
sse_url = f'http://localhost:8000/api/v1/jobs/{job_id}/events?token={token}'
req = urllib.request.Request(sse_url)
with urllib.request.urlopen(req) as resp:
    print('SSE connection opened with status:', resp.status)
    for _ in range(10):
        line = resp.readline().decode()
        if line.strip():
            print('SSE Event Line received:', line.strip())
            break

print('ALL SSE STREAMING AUTH PASSED SUCCESSFULLY!')
