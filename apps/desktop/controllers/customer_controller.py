# apps/desktop/controllers/customer_controller.py

from database.session import SessionLocal

from database.repositories.customer_repository import CustomerRepository


class CustomerController:

    def get_all_customers(self) -> dict:

        db = SessionLocal()

        try:

            customers = CustomerRepository.get_all(db)

            data = []

            for customer in customers:

                data.append({
                    "id": customer.id,
                    "name": customer.name,
                    "phone": customer.phone,
                    "email": customer.email,
                    "address": customer.address
                })

            return {
                "success": True,
                "message": "Customers fetched successfully",
                "data": data
            }

        except Exception as e:

            return {
                "success": False,
                "message": str(e),
                "data": []
            }

        finally:
            db.close()