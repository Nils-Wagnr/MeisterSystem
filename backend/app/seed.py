from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.comment import Comment
from app.models.enums import DepartmentEnum, RoleEnum, TicketPriorityEnum, TicketStatusEnum
from app.models.ticket import Ticket
from app.models.ticket_history import TicketHistory
from app.models.user import User
from app.models.worklog import WorkLog

DEFAULT_PASSWORD = "Werkstatt123!"


def seed_users(db: Session) -> dict[str, User]:
    predefined_users = [
        ("meister_schloss", "Anna Meister", RoleEnum.MEISTER, DepartmentEnum.SCHLOSSEREI),
        ("leiter_schloss", "Bernd Leiter", RoleEnum.WERKSTATTLEITER, DepartmentEnum.SCHLOSSEREI),
        ("mitarbeiter_schloss", "Clara Schlosser", RoleEnum.MITARBEITENDE, DepartmentEnum.SCHLOSSEREI),
        ("bereich_schloss", "Dieter Bereich", RoleEnum.BEREICHSLEITER, DepartmentEnum.SCHLOSSEREI),
        ("meister_elektro", "Eva Meister", RoleEnum.MEISTER, DepartmentEnum.ELEKTROWERKSTATT),
        ("leiter_elektro", "Frank Leiter", RoleEnum.WERKSTATTLEITER, DepartmentEnum.ELEKTROWERKSTATT),
        ("mitarbeiter_elektro", "Greta Elektrik", RoleEnum.MITARBEITENDE, DepartmentEnum.ELEKTROWERKSTATT),
        ("bereich_elektro", "Heinz Bereich", RoleEnum.BEREICHSLEITER, DepartmentEnum.ELEKTROWERKSTATT),
    ]
    users: dict[str, User] = {}
    for username, name, role, department in predefined_users:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            user = User(
                username=username,
                name=name,
                email=f"{username}@local.test",
                password_hash=get_password_hash(DEFAULT_PASSWORD),
                role=role,
                department=department,
                is_active=True,
            )
            db.add(user)
            db.flush()
        users[username] = user
    db.commit()
    return users


def seed_demo_tickets(db: Session, users: dict[str, User]) -> None:
    if db.query(Ticket).count() > 0:
        return

    tickets = [
        Ticket(
            title="Tor schliesst nicht sauber",
            description="Das Haupttor der Halle klemmt beim Schliessen und muss nachgestellt werden.",
            department=DepartmentEnum.SCHLOSSEREI,
            created_by_id=users["meister_schloss"].id,
            assigned_to_id=users["mitarbeiter_schloss"].id,
            status=TicketStatusEnum.IN_BEARBEITUNG,
            priority=TicketPriorityEnum.HOCH,
        ),
        Ticket(
            title="Steckdose an Werkbank ohne Spannung",
            description="Die linke Steckdose an Werkbank 3 liefert keine Spannung mehr.",
            department=DepartmentEnum.ELEKTROWERKSTATT,
            created_by_id=users["meister_elektro"].id,
            status=TicketStatusEnum.NEU,
            priority=TicketPriorityEnum.MITTEL,
        ),
    ]
    db.add_all(tickets)
    db.flush()

    db.add_all(
        [
            Comment(ticket_id=tickets[0].id, author_id=users["leiter_schloss"].id, text="Bitte Scharnier und Anschlag pruefen.", is_question=True),
            Comment(ticket_id=tickets[0].id, author_id=users["mitarbeiter_schloss"].id, text="Pruefung gestartet, Material ist vorhanden.", is_question=False),
            WorkLog(ticket_id=tickets[0].id, employee_id=users["mitarbeiter_schloss"].id, minutes=90, note="Demontage und Vermessung"),
            TicketHistory(ticket_id=tickets[0].id, action="ticket_erstellt", new_value=TicketStatusEnum.NEU.value, performed_by_user_id=users["meister_schloss"].id),
            TicketHistory(ticket_id=tickets[0].id, action="ticket_zugewiesen", new_value=users["mitarbeiter_schloss"].username, performed_by_user_id=users["leiter_schloss"].id),
            TicketHistory(ticket_id=tickets[0].id, action="status_geaendert", old_value=TicketStatusEnum.ZUGEWIESEN.value, new_value=TicketStatusEnum.IN_BEARBEITUNG.value, performed_by_user_id=users["mitarbeiter_schloss"].id),
            TicketHistory(ticket_id=tickets[1].id, action="ticket_erstellt", new_value=TicketStatusEnum.NEU.value, performed_by_user_id=users["meister_elektro"].id),
        ]
    )
    db.commit()


def main() -> None:
    if not settings.seed_demo_data:
        return

    db = SessionLocal()
    try:
        users = seed_users(db)
        seed_demo_tickets(db, users)
    finally:
        db.close()


if __name__ == "__main__":
    main()
