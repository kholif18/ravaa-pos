from sqlalchemy import select

from database.models.sale import Sale
from database.repositories.base_repository import BaseRepository


class SaleRepository(BaseRepository):

    def get_by_id(self, sale_id: str):
        stmt = select(Sale).where(
            Sale.id == sale_id
        )

        return self.session.scalar(stmt)

    def get_by_invoice(self, invoice_number: str):
        stmt = select(Sale).where(
            Sale.invoice_number == invoice_number
        )

        return self.session.scalar(stmt)

    def create(self, sale: Sale):
        self.session.add(sale)

        return sale