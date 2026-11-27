from app.infrastructure.persistence.database import Base, engine

from app.infrastructure.persistence.payment_model import PaymentModel


Base.metadata.create_all(bind=engine)
print("Payment Service tables created successfully.")