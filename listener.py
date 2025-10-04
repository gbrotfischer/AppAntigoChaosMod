# listener

import asyncio
from TikTokLive import TikTokLiveClient
from TikTokLive.events import FollowEvent
from constants import TRIGGER_IDS
from connectors import trigger_effect

def run_tiktok_listener(mappings, tiktok_username, paused_getter, stop_getter):
    """
    mappings: list of tuples
      (ev_cls, cat_id, act_id, thr_getter, en_getter, trigger_id, gift_filter)
    """
    counters = [{} for _ in mappings]
    seen_followers = [set() for _ in mappings]

    client = TikTokLiveClient(unique_id=tiktok_username)

    for idx, (
        ev_cls,
        cat_id,
        act_id,
        thr_getter,
        en_getter,
        trigger_id,
        gift_filter
    ) in enumerate(mappings):

        async def _handler(
            evt,
            idx=idx,
            ev_cls=ev_cls,
            cat_id=cat_id,
            act_id=act_id,
            thr_getter=thr_getter,
            en_getter=en_getter,
            trigger_id=trigger_id,
            gift_filter=gift_filter
        ):
            # pausa ou stop ou mapeamento desabilitado
            if paused_getter() or stop_getter() or not en_getter():
                return

            user = evt.user
            user_id = getattr(user, "unique_id", None) or getattr(user, "uniqueId", None)
            nickname = user.nickname

            # filtrar gift específico pelo nome
            if gift_filter is not None:
                # tenta extrair nome do gift do evento
                if hasattr(evt, "gift"):
                    evt_gift_name = (
                        getattr(evt.gift, "name", None)
                        or getattr(evt.gift, "name", None)
                        or getattr(evt.gift, "giftName", None)
                    )
                else:
                    evt_gift_name = (
                        getattr(evt, "giftName", None)
                        or getattr(evt, "gift_name", None)
                    )
                if evt_gift_name != gift_filter:
                    return

            # dedupe FollowEvent
            if ev_cls is FollowEvent:
                if user_id in seen_followers[idx]:
                    return
                seen_followers[idx].add(user_id)

            # delta de contagem (count, combo_count ou 1)
            delta = getattr(evt, "count", None) \
                  or getattr(evt, "combo_count", None) \
                  or 1
            prev = counters[idx].get(user_id, 0) + delta
            counters[idx][user_id] = prev

            print(f"[TikTok][{ev_cls.__name__}] {prev}/{thr_getter()} para {nickname}")

            # quando atingir threshold
            if prev >= thr_getter():
                counters[idx][user_id] = 0
                ctx = {
                    "triggerTypeId": trigger_id,
                    "userId":        user_id,
                    "username":      nickname,
                    "coins":         delta
                }
                # dispara em thread separada para não bloquear o loop
                asyncio.create_task(
                    asyncio.to_thread(trigger_effect, cat_id, act_id, ctx)
                )

        client.add_listener(ev_cls, _handler)

    # inicia o loop de eventos do TikTokLiveClient
    client.run()
