"""Setup PrintGuard via API with authentication."""
import asyncio
import httpx
import hashlib
import base64
import secrets

BASE_URL = "http://localhost:8000/api"

# Home Assistant Configuration
HA_URL = "http://10.0.0.222:8123"
HA_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiI1YjBhNDM3NWExODk0M2Y1YTM3Y2RmMDFmMmM5ODFhNyIsImlhdCI6MTc2Nzc4NzY1NSwiZXhwIjoyMDgzMTQ3NjU1fQ.LxzoHaaWkCl-B4Iuet5oRarwprBCjCFms_2-D9kDAw4"
CAMERA_ENTITY = "camera.core_one_buddy_cam"

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def generate_pkce():
    """Generate PKCE code_verifier and code_challenge."""
    code_verifier = secrets.token_urlsafe(64)[:64]
    digest = hashlib.sha256(code_verifier.encode()).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b'=').decode()
    return code_verifier, code_challenge


async def setup_printguard():
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 60)
        print("PrintGuard API Setup")
        print("=" * 60)
        
        # Step 1: Get authorization code using PKCE
        print("\n1. Authenticating...")
        code_verifier, code_challenge = generate_pkce()
        
        auth_response = await client.post(f"{BASE_URL}/auth/authorize", json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256"
        })
        
        if auth_response.status_code != 200:
            print(f"   Auth failed: {auth_response.text}")
            return
        
        auth_code = auth_response.json()["code"]
        print(f"   ✓ Got authorization code")
        
        # Step 2: Exchange code for token
        token_response = await client.post(f"{BASE_URL}/auth/token", json={
            "grant_type": "authorization_code",
            "code": auth_code,
            "code_verifier": code_verifier
        })
        
        if token_response.status_code != 200:
            print(f"   Token exchange failed: {token_response.text}")
            return
        
        access_token = token_response.json()["access_token"]
        print(f"   ✓ Got access token")
        
        # Set up headers for authenticated requests
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Cleanup: Delete existing printers and connections
        print("\nCleaning up existing configuration...")
        async with httpx.AsyncClient(timeout=10.0) as c:
            # Delete printers
            r = await c.get(f"{BASE_URL}/printers/", headers=headers)
            if r.status_code == 200:
                for printer in r.json():
                    print(f"   - Deleting printer: {printer['name']}")
                    await c.delete(f"{BASE_URL}/printers/{printer['id']}", headers=headers)
            
            # Delete connections
            r = await c.get(f"{BASE_URL}/connections/", headers=headers)
            if r.status_code == 200:
                for conn in r.json():
                    if conn["name"] == "Home Assistant":
                        print(f"   - Deleting connection: {conn['name']}")
                        await c.delete(f"{BASE_URL}/connections/{conn['id']}", headers=headers)
        
        # Step 3: Create connection
        print("\n2. Creating Home Assistant connection...")
        connection_response = await client.post(f"{BASE_URL}/connections/", 
            headers=headers,
            json={
                "name": "Home Assistant",
                "configuration": {
                    "provider": "homeassistant",
                    "url": HA_URL,
                    "api_key": HA_API_KEY
                }
            }
        )
        
        if connection_response.status_code != 201:
            print(f"   Connection failed: {connection_response.text}")
            return
        
        connection = connection_response.json()
        connection_id = connection["id"]
        print(f"   ✓ Connection created: {connection_id}")
        
        # Step 4: Create camera component
        print("\n3. Creating camera component...")
        component_response = await client.post(f"{BASE_URL}/components/",
            headers=headers,
            json={
                "type": "camera",
                "connection_id": connection_id,
                "config": {
                    "provider": "homeassistant",
                    "entity_id": CAMERA_ENTITY,
                    "brightness": 100.0,
                    "contrast": 100.0,
                    "sharpness": 100.0
                }
            }
        )
        
        if component_response.status_code != 201:
            print(f"   Component failed: {component_response.text}")
            return
        
        component = component_response.json()
        component_id = component["id"]
        print(f"   ✓ Camera component created: {component_id}")
        
        # Step 5: Create printer
        print("\n4. Creating printer...")
        printer_response = await client.post(f"{BASE_URL}/printers/",
            headers=headers,
            json={
                "name": "Core One 3D Printer",
                "detection_majority": 3,
                "camera_comp_id": component_id
            }
        )
        
        if printer_response.status_code != 201:
            print(f"   Printer failed: {printer_response.text}")
            return
        
        printer = printer_response.json()
        printer_id = printer["id"]
        print(f"   ✓ Printer created: {printer_id}")
        
        print("\n" + "=" * 60)
        print("Setup Complete!")
        print("=" * 60)
        print(f"\nConnection ID: {connection_id}")
        print(f"Camera ID:     {component_id}")
        print(f"Printer ID:    {printer_id}")
        print(f"\nCamera Entity: {CAMERA_ENTITY}")
        print(f"\nAPI:       http://localhost:8000")
        print("WebSocket: ws://localhost:8000/ws/live")


if __name__ == "__main__":
    asyncio.run(setup_printguard())
