"""Ticket management service — create, update, and query support tickets."""

from __future__ import annotations

from support_agents.data.customers import TICKETS
from support_agents.models.support import IssueCategory, SupportTicket


class TicketService:
    """Simulated ticket management system."""

    def __init__(
        self,
        tickets: dict[str, SupportTicket] | None = None,
        next_id: int = 6000,
    ) -> None:
        self._tickets = dict(tickets or TICKETS)
        self._next_id = next_id

    def get_ticket(self, ticket_id: str) -> SupportTicket | None:
        return self._tickets.get(ticket_id)

    def get_customer_tickets(self, customer_id: str) -> list[SupportTicket]:
        return [t for t in self._tickets.values() if t.customer_id == customer_id]

    def create_ticket(
        self,
        customer_id: str,
        category: IssueCategory,
        subject: str,
        priority: str = "normal",
    ) -> SupportTicket:
        ticket_id = f"TKT-{self._next_id}"
        self._next_id += 1
        ticket = SupportTicket(
            ticket_id=ticket_id,
            customer_id=customer_id,
            category=category,
            subject=subject,
            status="open",
            priority=priority,
        )
        self._tickets[ticket_id] = ticket
        return ticket

    def update_ticket(
        self,
        ticket_id: str,
        status: str | None = None,
        assigned_agent: str | None = None,
        note: str | None = None,
    ) -> SupportTicket | None:
        ticket = self._tickets.get(ticket_id)
        if not ticket:
            return None
        if status:
            ticket.status = status
        if assigned_agent:
            ticket.assigned_agent = assigned_agent
        if note:
            ticket.notes.append(note)
        return ticket
