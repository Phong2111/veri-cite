import urllib.request
import urllib.error
import json
import uuid

base = 'http://127.0.0.1:8000/api/v1'

print("=== 1. Testing unauthenticated request to /documents ===")
req = urllib.request.Request(f'{base}/documents')
try:
    urllib.request.urlopen(req)
    print("FAIL: Expected 401, got 200")
except urllib.error.HTTPError as e:
    assert e.code == 401, f"Expected 401, got {e.code}"
    print(f"PASS: Got 401 as expected ({e.read().decode()})")

print("\n=== 2. Testing login with wrong password ===")
req = urllib.request.Request(
    f'{base}/auth/login',
    data=json.dumps({"email": "phong.vo@university.edu", "password": "wrongpassword"}).encode(),
    headers={"Content-Type": "application/json"}
)
try:
    urllib.request.urlopen(req)
    print("FAIL: Expected 401")
except urllib.error.HTTPError as e:
    assert e.code == 401
    print(f"PASS: Got 401 as expected ({e.read().decode()})")

print("\n=== 3. Testing login with correct password ===")
req = urllib.request.Request(
    f'{base}/auth/login',
    data=json.dumps({"email": "phong.vo@university.edu", "password": "password123"}).encode(),
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req) as resp:
    assert resp.status == 200
    login_data = json.loads(resp.read().decode())
    token = login_data["access_token"]
    assert token, "Missing access_token"
    print(f"PASS: Logged in successfully, token={token[:30]}... user={login_data['name']}")

print("\n=== 4. Testing /auth/me with Bearer token ===")
req = urllib.request.Request(
    f'{base}/auth/me',
    headers={"Authorization": f"Bearer {token}"}
)
with urllib.request.urlopen(req) as resp:
    assert resp.status == 200
    me = json.loads(resp.read().decode())
    print(f"PASS: Authenticated as {me['name']} ({me['email']})")

print("\n=== 5. Testing /documents with Bearer token ===")
req = urllib.request.Request(
    f'{base}/documents',
    headers={"Authorization": f"Bearer {token}"}
)
with urllib.request.urlopen(req) as resp:
    assert resp.status == 200
    docs = json.loads(resp.read().decode())
    print(f"PASS: Retrieved {len(docs)} documents for user {me['email']}")

print("\n=== 6. Testing registration of new user and isolation ===")
new_email = f"user.{uuid.uuid4().hex[:6]}@school.edu"
req = urllib.request.Request(
    f'{base}/auth/register',
    data=json.dumps({
        "name": "New Faculty Member",
        "email": new_email,
        "password": "strongPassword!2026",
        "role": "researcher",
        "department": "Cybersecurity"
    }).encode(),
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req) as resp:
    assert resp.status == 201
    reg_data = json.loads(resp.read().decode())
    new_token = reg_data["access_token"]
    print(f"PASS: Registered new user {new_email}, token={new_token[:30]}...")

# New user checks /documents (should be empty for new user)
req = urllib.request.Request(
    f'{base}/documents',
    headers={"Authorization": f"Bearer {new_token}"}
)
with urllib.request.urlopen(req) as resp:
    assert resp.status == 200
    new_user_docs = json.loads(resp.read().decode())
    assert len(new_user_docs) == 0, f"Expected 0 documents for brand new user, got {len(new_user_docs)}"
    print("PASS: Multi-user isolation verified: new user sees 0 documents!")

print("\n==========================================")
print("ALL LIVE BACKEND AUTH & ISOLATION CHECKS PASSED!")
print("==========================================")
