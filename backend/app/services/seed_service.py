from __future__ import annotations

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket


DEFAULT_TICKETS = [
    {"customer_name": "Ana Souza", "channel": "email", "subject": "Problema no pagamento", "status": "open", "priority": "high"},
    {"customer_name": "Bruno Lima", "channel": "chat", "subject": "Dúvida sobre plano", "status": "pending", "priority": "normal"},
    {"customer_name": "Carla Mendes", "channel": "whatsapp", "subject": "Pedido atrasado", "status": "open", "priority": "normal"},
    {"customer_name": "Diego Santos", "channel": "email", "subject": "Reembolso", "status": "open", "priority": "high"},
    {"customer_name": "Ellen Rocha", "channel": "chat", "subject": "Erro ao logar", "status": "pending", "priority": "high"},
    {"customer_name": "Felipe Costa", "channel": "email", "subject": "Nota fiscal", "status": "open", "priority": "low"},
    {"customer_name": "Gabi Alves", "channel": "whatsapp", "subject": "Troca de produto", "status": "open", "priority": "normal"},
    {"customer_name": "Henrique Dias", "channel": "email", "subject": "Cancelamento", "status": "pending", "priority": "normal"},
    {"customer_name": "Isabela Nunes", "channel": "chat", "subject": "Bug no checkout", "status": "open", "priority": "high"},
    {"customer_name": "João Ribeiro", "channel": "email", "subject": "Senha não chega", "status": "open", "priority": "normal"},
    {"customer_name": "Karla Freitas", "channel": "whatsapp", "subject": "Endereço errado", "status": "open", "priority": "normal"},
    {"customer_name": "Lucas Matos", "channel": "chat", "subject": "Fatura duplicada", "status": "pending", "priority": "high"},
    {"customer_name": "Marina Paz", "channel": "email", "subject": "Acesso ao painel", "status": "open", "priority": "low"},
    {"customer_name": "Natan Silva", "channel": "whatsapp", "subject": "Cupom inválido", "status": "open", "priority": "normal"},
    {"customer_name": "Olivia Braga", "channel": "email", "subject": "Atualizar cadastro", "status": "open", "priority": "low"},
    {"customer_name": "Paulo Henrique", "channel": "chat", "subject": "Integração API", "status": "pending", "priority": "normal"},
    {"customer_name": "Rafaela Gomes", "channel": "email", "subject": "Erro 500 ao finalizar", "status": "open", "priority": "high"},
    {"customer_name": "Sérgio Melo", "channel": "whatsapp", "subject": "Produto com defeito", "status": "open", "priority": "high"},
    {"customer_name": "Tainá Barros", "channel": "chat", "subject": "Acompanhamento do pedido", "status": "open", "priority": "normal"},
    {"customer_name": "Vitor Lopes", "channel": "email", "subject": "Dúvida sobre cobrança", "status": "pending", "priority": "normal"},
]


async def seed_if_empty(session: AsyncSession) -> None:
    """
    Inserts 20 tickets into the first startup if the table is empty.
    """
    result = await session.execute(select(func.count(Ticket.id)))
    total = int(result.scalar_one())

    if total > 0:
        return

    session.add_all([Ticket(**row) for row in DEFAULT_TICKETS])
    await session.commit()
