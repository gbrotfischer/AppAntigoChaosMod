# connectors.py

import os
import requests
from constants import BAKOSHI_BASE as DEFAULT_BAKOSHI_BASE

# Permite sobrepor a URL base via variável de ambiente, se quiser:
BAKOSHI_BASE = os.getenv("BAKOSHI_BASE", DEFAULT_BAKOSHI_BASE)

def get_categories():
    """
    GET /api/features/categories
    Retorna lista de categorias disponíveis.
    """
    url = f"{BAKOSHI_BASE}/api/features/categories"
    r = requests.get(url, timeout=3)
    r.raise_for_status()
    return r.json().get("data", [])


def get_actions(category_id: str):
    """
    GET /api/features/actions?categoryId=...
    Retorna lista de ações para a categoria selecionada.
    """
    url = f"{BAKOSHI_BASE}/api/features/actions"
    r = requests.get(url, params={"categoryId": category_id}, timeout=3)
    r.raise_for_status()
    return r.json().get("data", [])


def trigger_effect(category_id: str, action_id: str, ctx: dict):
    """
    Dispara o evento no Bacoche:

    POST {BAKOSHI_BASE}/api/features/actions/exec
    Payload esperado pelo Bacoche:
    {
        "categoryId": <CATEGORY_ID>,
        "actionId":   <ACTION_ID>,
        "context":    {
            "triggerTypeId": ...,
            "userId":        ...,
            "username":      ...,
            "coins":         ...
        }
    }
    """
    # Monte o JSON exatamente como o seu Bacoche App documenta:
    payload = {
        "categoryId": category_id,
        "actionId":   action_id,
        "context":    ctx,            # <--- aqui vai todo o seu ctx com triggerTypeId, userId etc.
    }

    url = f"{BAKOSHI_BASE}/api/features/actions/exec"
    print("[trigger_effect] POST", url)
    print("[trigger_effect] payload:", payload)

    try:
        resp = requests.post(url, json=payload, timeout=5)
        resp.raise_for_status()
        print(f"[trigger_effect] OK → action {action_id}")
    except Exception as e:
        print(f"[trigger_effect] ERRO ao chamar Bacoche: {e}")
