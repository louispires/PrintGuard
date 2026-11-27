import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from . import BaseService
from ..schemas.tables.printers import Printer
from ..schemas.tables.components import DeviceComponent
from ..schemas.interactions.printers import PrinterCreate
from ...state.manager import GlobalStateManager
from ...state.models import WebSocketEvent

class PrinterService(BaseService[Printer, PrinterCreate]):
    def __init__(self, session: AsyncSession, state_manager: GlobalStateManager):
        super().__init__(Printer, session, state_manager, WebSocketEvent.PRINTER_UPDATE)

    def _build_details_query(self, printer_id: Optional[uuid.UUID] = None):
        """Build a query with all nested relationships eagerly loaded."""
        query = select(Printer)
        if printer_id:
            query = query.where(Printer.id == printer_id)
        
        # Eager load all components AND their connections
        query = query.options(
            joinedload(Printer.camera_component).joinedload(DeviceComponent.connection),
            joinedload(Printer.status_component).joinedload(DeviceComponent.connection),
            joinedload(Printer.start_control).joinedload(DeviceComponent.connection),
            joinedload(Printer.stop_control).joinedload(DeviceComponent.connection),
        )
        return query

    async def get_printer_details(self, printer_id: uuid.UUID) -> Optional[Printer]:
        query = self._build_details_query(printer_id)
        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def list_printers_details(self) -> List[Printer]:
        query = self._build_details_query()
        result = await self.session.execute(query)
        return list(result.unique().scalars().all())