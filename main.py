from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from customer_ticket_api.database import engine, Base, get_db
from customer_ticket_api import models
from customer_ticket_api.schemas import TicketCreate
from customer_ticket_api.logging_config import logger


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Service Ticket API",
    description="API for managing customer support tickets",
    version="1.0.0"
)


# Audit Trail Function
def record_audit(
    db: Session,
    ticket_id: int,
    action: str,
    old_value=None,
    new_value=None
):
    audit = models.TicketAudit(
        ticket_id=ticket_id,
        action=action,
        old_value=old_value,
        new_value=new_value
    )

    db.add(audit)
    db.commit()


# Home
@app.get("/")
def home():

    logger.info("Home endpoint accessed")

    return {
        "message": "Welcome to Customer Service Ticket API",
        "status": "Running Successfully"
    }


# 1. Create Ticket
@app.post("/tickets")
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db)
):

    new_ticket = models.Ticket(**ticket_data.model_dump())

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    record_audit(
        db,
        new_ticket.id,
        "Ticket Created",
        None,
        new_ticket.status
    )

    return {
        "message": "Ticket created successfully",
        "ticket_id": new_ticket.id,
        "customer_name": new_ticket.customer_name,
        "subject": new_ticket.subject,
        "priority": new_ticket.priority,
        "status": new_ticket.status
    }


# 2. View All Tickets
@app.get("/tickets")
def get_all_tickets(db: Session = Depends(get_db)):

    tickets = db.query(models.Ticket).all()

    return tickets


# 3. Search Tickets
@app.get("/search-tickets")
def search_tickets(
    keyword: str,
    db: Session = Depends(get_db)
):

    tickets = db.query(models.Ticket).filter(
        (models.Ticket.customer_name.ilike(f"%{keyword}%")) |
        (models.Ticket.customer_email.ilike(f"%{keyword}%")) |
        (models.Ticket.subject.ilike(f"%{keyword}%"))
    ).all()

    return {
        "total_results": len(tickets),
        "tickets": tickets
    }


# 4. View Ticket by ID
@app.get("/tickets/{ticket_id}")
def get_ticket_by_id(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.query(models.Ticket).filter(
        models.Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


# 5. Assign Ticket to Agent
@app.put("/tickets/{ticket_id}/assign")
def assign_ticket(
    ticket_id: int,
    agent_name: str,
    db: Session = Depends(get_db)
):

    ticket = db.query(models.Ticket).filter(
        models.Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    old_agent = ticket.assigned_to
    ticket.assigned_to = agent_name

    db.commit()
    db.refresh(ticket)

    record_audit(
        db,
        ticket.id,
        "Agent Assigned",
        old_agent,
        ticket.assigned_to
    )

    return {
        "message": "Ticket assigned successfully",
        "ticket_id": ticket.id,
        "assigned_to": ticket.assigned_to
    }


# 6. Update Ticket Status
@app.put("/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    new_status: str,
    db: Session = Depends(get_db)
):

    ticket = db.query(models.Ticket).filter(
        models.Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if new_status not in ["Open", "In Progress", "Closed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )

    old_status = ticket.status
    ticket.status = new_status

    db.commit()
    db.refresh(ticket)

    record_audit(
        db,
        ticket.id,
        "Status Updated",
        old_status,
        ticket.status
    )

    return {
        "message": "Ticket status updated successfully",
        "ticket_id": ticket.id,
        "new_status": ticket.status
    }


# 7. Filter Tickets by Priority
@app.get("/tickets/priority/{priority}")
def filter_tickets_by_priority(
    priority: str,
    db: Session = Depends(get_db)
):

    if priority not in ["Low", "Medium", "High"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid priority"
        )

    tickets = db.query(models.Ticket).filter(
        models.Ticket.priority == priority
    ).all()

    return {
        "priority": priority,
        "total_results": len(tickets),
        "tickets": tickets
    }


# 8. Calculate SLA
def calculate_sla(priority: str):

    current_time = datetime.now()

    if priority == "High":
        deadline = current_time + timedelta(hours=4)

    elif priority == "Medium":
        deadline = current_time + timedelta(hours=24)

    elif priority == "Low":
        deadline = current_time + timedelta(hours=48)

    else:
        return None

    return deadline


# 9. Get Ticket SLA Deadline
@app.get("/tickets/{ticket_id}/sla")
def get_ticket_sla(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.query(models.Ticket).filter(
        models.Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if ticket.sla_deadline is None:
        ticket.sla_deadline = calculate_sla(ticket.priority)

        db.commit()
        db.refresh(ticket)

    return {
        "ticket_id": ticket.id,
        "priority": ticket.priority,
        "created_at": ticket.created_at,
        "sla_deadline": ticket.sla_deadline
    }


# 10. Get Ticket Audit History
@app.get("/tickets/{ticket_id}/audit")
def get_ticket_audit(
    ticket_id: int,
    db: Session = Depends(get_db)
):

    ticket = db.query(models.Ticket).filter(
        models.Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    history = db.query(models.TicketAudit).filter(
        models.TicketAudit.ticket_id == ticket_id
    ).order_by(
        models.TicketAudit.changed_at.asc()
    ).all()

    return {
        "ticket_id": ticket_id,
        "total_records": len(history),
        "audit_history": history
    }