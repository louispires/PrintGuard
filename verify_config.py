import asyncio
import httpx

async def check():
    async with httpx.AsyncClient() as c:
        auth = await c.post('http://localhost:8000/api/auth/token', json={
            'grant_type': 'client_credentials', 
            'client_id': 'e1ad84aa-ca57-4959-9f4c-f9698f90bece',
            'client_secret': 'HA_PrintGuard_eYpx-gKHQjFrYwD2qVLFggcGWaYdbVbT'
        })
        token = auth.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}

        r = await c.get('http://localhost:8000/api/printers/', headers=headers)
        printers = r.json()
        if not printers:
            print("No printers found")
            return

        printer = printers[0]
        print(f"Printer: {printer['name']}")
        
        cam = printer.get('camera_component')
        if cam:
            conn_id = cam.get('connection_id')
            r = await c.get(f'http://localhost:8000/api/connections/{conn_id}', headers=headers)
            conn = r.json()
            print(f"Connection URL: {conn['configuration']['url']}")
            print(f"Camera Entity: {cam['config']['entity_id']}")

if __name__ == "__main__":
    asyncio.run(check())
