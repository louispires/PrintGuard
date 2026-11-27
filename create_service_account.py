"""Create a service account for Home Assistant integration."""
import asyncio
import sys
import secrets

sys.path.insert(0, '/app')

from printguard.core.db.session import init_db, get_session_ctx
from printguard.core.db.schemas.interactions.identities import ServiceAccountCreate
from printguard.core.db.types import ScopeType
from printguard.core.redis_client import init_redis

# Generate a secure client secret  
CLIENT_SECRET = "HA_PrintGuard_" + secrets.token_urlsafe(24)

async def create_ha_service_account():
    print("=" * 60)
    print("Creating Home Assistant Service Account")
    print("=" * 60)
    
    await init_redis()
    await init_db()
    
    async with get_session_ctx() as services:
        data = ServiceAccountCreate(
            client_secret=CLIENT_SECRET,
            scopes=[ScopeType.USER]
        )
        identity = await services.identities.create_service_account(data)
        
        print("\n✓ Service Account Created!")
        print("\n" + "=" * 60)
        print("HOME ASSISTANT CREDENTIALS")
        print("=" * 60)
        print(f"\nClient ID:     {identity.id}")
        print(f"Client Secret: {CLIENT_SECRET}")
        print("\nUse these credentials in Home Assistant to connect to PrintGuard.")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(create_ha_service_account())
