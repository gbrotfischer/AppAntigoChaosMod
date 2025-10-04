# constants

from TikTokLive.events import FollowEvent, LikeEvent, CommentEvent, GiftEvent

# Mapeamento de nome de evento para classe
EVENTS = {
    "Follow":  FollowEvent,
    "Like":    LikeEvent,
    "Comment": CommentEvent,
    "Gift":    GiftEvent,
}

# triggerTypeId conforme spec Bakoshi/TikFinity
TRIGGER_IDS = {
    FollowEvent:   9,
    LikeEvent:     7,
    CommentEvent: 11,
    GiftEvent:     3,
}

# Endpoint base do Bakoshi
BAKOSHI_BASE = "http://127.0.0.1:8832"