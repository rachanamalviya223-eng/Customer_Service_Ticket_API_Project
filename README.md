# Customer Service Ticket API

## 1. Project Overview

Customer Service Ticket API is a backend application developed using Python and FastAPI.

It helps manage customer complaints and support tickets.

## 2. Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite Database
- Pydantic
- Pytest
- Uvicorn

## 3. Features

1. Create Customer Tickets
2. View All Tickets
3. Search Tickets
4. Assign Tickets to Agents
5. Update Ticket Status
6. Filter Tickets by Priority
7. SLA Tracking
8. Audit Trail
9. Error Handling
10. Logging System

## 4. Project Structure

- data/database
- docs/evidence
- logs
- src/customer_ticket_api
- tests/test_api.py
- README.md
- requirements.txt

## 5. How to Run the Project

Activate virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start server:

```powershell
py -m uvicorn customer_ticket_api.main:app --reload --app-dir src
```

Open API documentation:

http://127.0.0.1:8000/docs

## 6. Testing

Testing is performed using Pytest.

Command:

```powershell
py -m pytest -v
```

Test Result:

- Total Tests: 4
- Passed: 4
- Failed: 0

## 7. Conclusion

The Customer Service Ticket API successfully manages customer support tickets. It provides ticket creation, assignment, searching, priority filtering, SLA tracking and audit history.