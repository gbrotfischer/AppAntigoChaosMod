# auditor

import logging

# configura o logger de auditoria
logger = logging.getLogger("gta_live_connector.audit")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler("audit.log", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

def audit_event(evt_name: str, mapping: dict):
    """
    Registra no audit.log cada disparo de evento.
    """
    logger.info(f"Disparando {evt_name} → categoria={mapping['categoryId']} ação={mapping['actionId']} usuário={mapping['context']['username']}")
