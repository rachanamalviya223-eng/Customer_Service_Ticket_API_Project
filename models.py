from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

from customer_ticket_api.database import Base


class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    customer_name = Column(String(100), nullable=False)

    customer_email = Column(String(150), nullable=False)

    subject = Column(String(200), nullable=False)

    description = Column(Text, nullable=False)

    priority = Column(String(20), default="Medium")

    status = Column(String(30), default="Open")

    assigned_to = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    sla_deadline = Column(DateTime, nullable=True)

class TicketAudit(Base):

    __tablename__ = "ticket_audits"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(Integer, nullable=False)

    action = Column(String(200), nullable=False)

    old_value = Column(String(200), nullable=True)

    new_value = Column(String(200), nullable=True)

    changed_at = Column(DateTime, default=datetime.utcnow)

