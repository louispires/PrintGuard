"""Bootstrap script to create admin user and configure PrintGuard with Home Assistant.

This script runs inside the Docker container to access the database directly.
"""
import asyncio
import sys
import uuid

# Add printguard to path
sys.path.insert(0, '/app')

from printguard.core.db.session import init_db, get_session_ctx
from printguard.core.db.schemas.interactions.identities import UserCreate
from printguard.core.db.types import ScopeType
from printguard.core.redis_client import init_redis, close_redis


# Home Assistant Configuration
HA_URL = "https://homeassistant.louispires.com/"
HA_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiI2M2U1MGRjYTA0NzE0NjI1YjAxYTYyOGQwM2NhMzZjOCIsImlhdCI6MTc2Nzc4MTA4OCwiZXhwIjoyMDgzMTQxMDg4fQ.FV86GtQqhRpudklCP73JEVy136jgUAI3Ky1b8RipCSg"
CAMERA_ENTITY = "camera.core_one_buddy_cam"

# Admin user credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


async def bootstrap():
    print("=" * 60)
    print("PrintGuard Bootstrap Script")
    print("=" * 60)
    
    # Initialize Redis
    await init_redis()
    
    # Initialize database
    await init_db()
    
    async with get_session_ctx() as services:
        # Step 1: Create admin user
        print("\n1. Creating admin user...")
        existing_user = await services.identities.get_user_by_username(ADMIN_USERNAME)
        if existing_user:
            print(f"   ! User '{ADMIN_USERNAME}' already exists")
        else:
            user_data = UserCreate(
                username=ADMIN_USERNAME,
                password=ADMIN_PASSWORD,
                scopes=[ScopeType.ADMIN]
            )
            identity = await services.identities.create_user(user_data)
            print(f"   ✓ Admin user created: {identity.id}")
            print(f"   Username: {ADMIN_USERNAME}")
            print(f"   Password: {ADMIN_PASSWORD}")
        
        # Step 2: Create Home Assistant connection
        print("\n2. Creating Home Assistant connection...")
        from printguard.core.db.schemas.interactions.connections import ConnectionCreate
        
        connection_data = ConnectionCreate(
            name="Home Assistant",
            configuration={
                "provider": "homeassistant",
                "url": HA_URL,
                "api_key": HA_API_KEY
            }
        )
        connection = await services.connections.create(connection_data)
        connection_id = connection.id
        print(f"   ✓ Connection created: {connection_id}")
        
        # Step 3: Create camera component
        print("\n3. Creating camera component...")
        from printguard.core.db.schemas.interactions.components import ComponentCreate
        
        component_data = ComponentCreate(
            type="camera",
            connection_id=connection_id,
            config={
                "provider": "homeassistant",
                "entity_id": CAMERA_ENTITY,
                "brightness": 100.0,
                "contrast": 100.0,
                "sharpness": 100.0
            }
        )
        component = await services.components.create(component_data)
        component_id = component.id
        print(f"   ✓ Camera component created: {component_id}")
        
        # Step 4: Create printer
        print("\n4. Creating printer...")
        from printguard.core.db.schemas.interactions.printers import PrinterCreate
        
        printer_data = PrinterCreate(
            name="Core One 3D Printer",
            detection_majority=3,
            camera_comp_id=component_id
        )
        printer = await services.printers.create(printer_data)
        printer_id = printer.id
        print(f"   ✓ Printer created: {printer_id}")
        
        print("\n" + "=" * 60)
        print("Bootstrap Complete!")
        print("=" * 60)
        print(f"\nAdmin Credentials:")
        print(f"  Username: {ADMIN_USERNAME}")
        print(f"  Password: {ADMIN_PASSWORD}")
        print(f"\nPrinter ID: {printer_id}")
        print(f"Camera: {CAMERA_ENTITY}")
        print(f"\nAPI: http://localhost:8000")
        print("WebSocket: ws://localhost:8000/ws/live")


if __name__ == "__main__":
    asyncio.run(bootstrap())
