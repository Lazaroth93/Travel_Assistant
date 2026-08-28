"""Estado global en memoria del agente.

Nota: es un almacén efímero (se pierde al reiniciar el proceso). En una
fase posterior debería migrarse a una base de datos o caché persistente.
"""

# Estado global del agente
agent_state = {
    "messages": [],
    "pending_approvals": {},
    "execution_log": []
}