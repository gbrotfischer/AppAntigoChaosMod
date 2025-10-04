# profile

import json
from tkinter import filedialog, messagebox

def new_profile(app):
    """
    Limpa todos os campos e mapeamentos, retornando ao estado inicial.
    """
    # Reabilita o campo de usuário
    app.ent_user.config(state="normal")
    # Remove todas as linhas de mapeamento
    for r in list(app.rows):
        r["frame"].destroy()
        app.rows.remove(r)
    # Adiciona uma linha vazia
    app.add_row()

def save_profile(app):
    """
    Salva o perfil atual (username + mapeamentos) em um arquivo JSON.
    """
    cfg = {
        "username": app.ent_user.get().strip(),
        "mappings": []
    }
    # Monta os mapeamentos
    for r in app.rows:
        cfg["mappings"].append({
            "event":      r["evt_cb"].get(),
            "categoryId": app.categories[r["cat_cb"].get()],
            "actionId":   r["actions_dict"][r["act_cb"].get()],
            "threshold":  int(r["thr_sb"].get()),
            "enabled":    r["var_enabled"].get(),
            "gift_cb":    r["gift_cb"].get(),
        })

    # Pergunta onde salvar
    path = filedialog.asksaveasfilename(
        defaultextension=".json",
        filetypes=[("JSON", "*.json")],
        title="Salvar Perfil…"
    )
    if not path:
        return

    # Escreve o JSON no disco
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("OK", f"Perfil salvo em:\n{path}")
    except Exception as e:
        messagebox.showerror("Erro ao salvar", str(e))

def load_profile(app):
    """
    Carrega um perfil de arquivo JSON e preenche a UI.
    """
    path = filedialog.askopenfilename(
        filetypes=[("JSON", "*.json")],
        title="Carregar Perfil…"
    )
    if not path:
        return

    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception as e:
        messagebox.showerror("Erro ao carregar", str(e))
        return

    # Preenche o username
    app.ent_user.config(state="normal")
    app.ent_user.delete(0, "end")
    app.ent_user.insert(0, cfg.get("username", ""))

    # Limpa linhas atuais
    for r in list(app.rows):
        r["frame"].destroy()
        app.rows.remove(r)

    # Recria cada mapeamento salvo
    for m in cfg.get("mappings", []):
        app.add_row()
        r = app.rows[-1]

        # habilita/desabilita
        r["var_enabled"].set(m.get("enabled", True))

        # evento
        r["evt_cb"].set(m.get("event", r["evt_cb"]["values"][0]))
        app.on_event_selected(r)

        # categoria
        cat_name = next(
            (k for k, v in app.categories.items() if v == m.get("categoryId")),
            None
        )
        if cat_name:
            r["cat_cb"].set(cat_name)
        app.on_cat_selected(r)

        # ação
        act_name = next(
            (k for k, v in r["actions_dict"].items() if v == m.get("actionId")),
            None
        )
        if act_name:
            r["act_cb"].set(act_name)

        # Presente especifico
        r["gift_cb"].set(m.get("gift_cb", r["gift_cb"]["values"][0]))

        # threshold
        r["thr_sb"].delete(0, "end")
        r["thr_sb"].insert(0, str(m.get("threshold", 1)))
    messagebox.showinfo("OK", f"Perfil carregado de:\n{path}")
