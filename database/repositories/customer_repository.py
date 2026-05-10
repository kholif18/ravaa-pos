from sqlalchemy import select

from database.models.customer import Customer
from database.repositories.base_repository import BaseRepository


class CustomerRepository(BaseRepository):

    def get_by_id(self, customer_id: str):
        stmt = select(Customer).where(
            Customer.id == customer_id
        )

        return self.session.scalar(stmt)

    def get_all(self):
        stmt = select(Customer).order_by(
            Customer.name.asc()
        )

        return self.session.scalars(stmt).all()

    def create(self, customer: Customer):
        self.session.add(customer)

        return customer