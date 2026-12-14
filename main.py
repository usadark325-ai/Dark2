import time
import asyncio
import json
import os
import random
import re
from contextlib import suppress
from typing import Optional, Dict, List, Tuple, Set

from telethon import Button, TelegramClient, events
from telethon.errors import FloodWaitError, SessionPasswordNeededError, UserNotParticipantError
from telethon.sessions import StringSession
from telethon.tl.functions.channels import (
    EditBannedRequest,
    GetParticipantRequest,
    GetParticipantsRequest,
    InviteToChannelRequest,
    LeaveChannelRequest,
)
from telethon.tl.functions.messages import (
    AddChatUserRequest,
    ExportChatInviteRequest,
    ForwardMessagesRequest,
    ImportChatInviteRequest,
    SendReactionRequest,
)
from telethon.tl.types import ChannelParticipantsKicked, ChatBannedRights
from telethon.tl import functions, types
from telethon.tl.types import ReactionEmoji

API_ID = 39520151
API_HASH = "f00c6ef383311eeb5db19bde2d15a9b1"
BOT_TOKEN = "9054003370:AAFSqluiyVnOrotu0G3S_UHSG3AKAFS6azo"
MUST_JOIN_CHANNEL = "DARKXSIU"

DB_FILE = "dark_plus_sessions.json"
SUPER_IDS = {
    8885270322,

}
PREFIX = "+"
DELAY = 0.6

RAID_LINES: List[str] = [
    "मेरेसे Behes करके Tu बस Apne Maa ❤️💁‍♂️ के Customer कम krva रहा है 🗣️",
    "Gulam तेरी zindegi मेरे mood के upar depend h जब crega तब तेरी ma चोदूंगा🤗🔥🤗🔥",
    "𝗜𝗡𝗗𝗜𝗔 𝗜𝗦 𝗠𝗬 𝗖𝗢𝗨𝗡𝗧𝗥𝗬 𝗔𝗡𝗗 𝗔𝗟𝗟 𝗜𝗡𝗗𝗜𝗔𝗡𝗦 𝗔𝗥𝗘 𝗙𝗨𝗖𝗞𝗜𝗡𝗚 𝗬𝗢𝗨𝗥 𝗠𝗢𝗠 𝗔𝗛𝗛😩 𝗔𝗛𝗛😍❤️‍🔥",
    "कुत्ते awaz nikal ab ⁉️-🤢❤️",
    "NY NY KUCH NAHI SUNUNGA TERI TO MAA CUD GYI 🙌🏻😂🙌🏻😂🙌🏻😂🙌🏻😂🔥🔥ok..,",
    "try maa chod dalunga ree  try Mkc pe lathi charge hojayega aaaj🤣💔😭",
    "yeh le Teri maa ch4d ke fek di"
]

# ==============================================================================
# ✏️  YAHAN APNI +fuck LINES SET KAREIN (1 cycle mein 4 messages jayenge)
# ==============================================================================
FUCK_LINES: List[str] = [
    # 👇 Yahan apni custom +fuck lines add karein:
    "𝗠𝗘𝗡𝗘 𝗦𝗨𝗡𝗔 𝗛 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗥𝗔𝗜𝗟 𝗠𝗘 𝗛𝗜𝗝𝗗𝗜 𝗕𝗡𝗞𝗘 𝗚𝗛𝗨𝗠𝗧𝗜 𝗛_🤍_💜_🩵_🩷_🧡_",
    "𝘤𝘩𝘢𝘭 𝘳𝘯𝘥𝘪𝘬𝘦 𝘣𝘢𝘤𝘩𝘦 𝘵𝘦𝘳𝘪 𝘮𝘢𝘬𝘢 𝘣𝘩𝘰𝘴𝘥𝘢",
    "😝 Beta 🥶 लंड 🔥 पकड़ 😡 muh 😜 pe 😁 रगड़ 😂",
    "𝘛𝘙𝘐 𝘔𝘈𝘈𝘒𝘖 𝘋𝘈𝘙𝘒 𝘊𝘏𝘖𝘋𝘌 𝘉𝘌𝘛𝘈😂💔😂💔😂💔😂💔",
    "Chup Rndyke"
]

# ==============================================================================
# ✏️  OPTIONAL DEFAULT PIC (+picspam ke liye agar bina reply ke chalana ho)
# ==============================================================================
PICSPAM_MEDIA: str = ""  # e.g. "photo.jpg" ya "https://..," (khali chhod sakte ho)

# ==============================================================================
# ✏️  AI VOICE NOTE (+vn <text>) SETTINGS
# ==============================================================================
VN_LANG: str = "hi"  # "hi" (Hindi/Hinglish) ya "en" (English)

active_clients: Dict[str, TelegramClient] = {}
raid_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
fspam_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
picspam_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
fuck_tasks: Dict[Tuple[str, int], asyncio.Task] = {}
reply_targets: Dict[Tuple[str, int], int] = {}
cslide_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
react_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
fuck_targets: Dict[Tuple[str, int], Tuple[int, str]] = {}
self_react_emoji: Dict[Tuple[str, int], str] = {}
cloned_backups: Dict[str, dict] = {}
saved_bots_by_cid: Dict[str, List[str]] = {}
custom_emoji_packs_by_cid: Dict[str, dict] = {}
global_delay: float = DELAY
muted_users: Dict[Tuple[str, int], set] = {}
muteall_chats: set = set()
sudo_users: Dict[str, set] = {}
login_steps: Dict[str, str] = {}
login_temp: Dict[str, dict] = {}
state_locks: Dict[str, asyncio.Lock] = {}


try:
    import uvloop
    uvloop.install()
    LOOP_ENGINE = "uvloop"
except Exception:
    LOOP_ENGINE = "asyncio"

START_TIME = time.time()
HOSTED_START_MAP: Dict[str, float] = {}


def _fmt_uptime(since_ts: Optional[float] = None) -> str:
    base = since_ts if since_ts is not None else START_TIME
    sec = max(0, int(time.time() - base))
    d, rem = divmod(sec, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    return f"{d}d {h}h {m}m {s}s"


def _build_console_menu(cid: str, client_name: str) -> str:
    parts = [
        "⚡ 𝐻𝑈𝑁𝑇𝐸𝑅𝐸𝑌𝐸 𝐶𝑂𝑁𝑆𝑂𝐿𝐸",
        "━━━━━━━━━━━━━━━━━━━━━━",
        f"👤 𝐴𝑐𝑐: {client_name} | 𝑂𝑤𝑛𝑒𝑟: ⏱ {_fmt_uptime()}",
        f"🎛️ 𝑃𝑓𝑥: {PREFIX} | 𝑆𝑢𝑝𝑒𝑟: < (𝑆𝑌𝑁𝐶) | 𝐷𝑒𝑙𝑎𝑦: {global_delay}𝑠",
        "",
        "⚔️ 𝑅𝐴𝐼𝐷𝑆, 𝑆𝐿𝐼𝐷𝐸𝑆 & 𝑆𝑃𝐴𝑀 (𝑆𝑇𝐴𝑅𝑇 → 𝑆𝑇𝑂𝑃)",
        "• +assault / +assualt → +stopassault / +stopassualt (𝑅𝑎𝑖𝑑 𝑙𝑜𝑜𝑝)",
        "• +fuck → +sf (4-𝑚𝑠𝑔 𝑜𝑛 𝑡𝑎𝑟𝑔𝑒𝑡 𝑟𝑒𝑝𝑙𝑦) | +delmine / +purge (𝐷𝑒𝑙𝑒𝑡𝑒 𝑚𝑠𝑔𝑠)",
        "• +fspam → +stopfspam (𝐹𝑤𝑑 𝑠𝑝𝑎𝑚)",
        "• +cslide <𝑡𝑥𝑡> → +cs (𝐶𝑢𝑠𝑡𝑜𝑚 1-1 𝑠𝑙𝑖𝑑𝑒)",
        "• +reply → +sr (1-1 𝑟𝑒𝑝𝑙𝑦 𝑙𝑜𝑜𝑝)",
        "• +picspam → +ps (𝑃𝑖𝑐 𝑠𝑝𝑎𝑚)",
        "",
        "👁️ 𝐻𝑈𝑁𝑇𝐸𝑅𝐸𝑌𝐸, 𝑉𝑂𝐼𝐶𝐸 & 𝑅𝐸𝐴𝐶𝑇𝑆",
        "• +vn <𝑡𝑥𝑡> (𝐴𝐼 𝑉𝑜𝑖𝑐𝑒 𝑁𝑜𝑡𝑒) | 1-𝑉𝑖𝑒𝑤 𝑀𝑒𝑑𝑖𝑎 → 𝑆𝑎𝑣𝑒𝑑 𝑀𝑠𝑔𝑠 (𝐴𝑢𝑡𝑜)",
        "• +react [𝑒𝑚𝑜𝑗𝑖] → +stopreact | +ero [𝑒𝑚𝑜𝑗𝑖] → +er (𝑆𝑒𝑙𝑓 𝑟𝑒𝑎𝑐𝑡)",
        "",
        "👥 𝐺𝐶 𝐴𝐶𝐶𝑆 & 𝑀𝑂𝐷𝐸𝑅𝐴𝑇𝐼𝑂𝑁",
        "• +setbot <@𝑏𝑜𝑡𝑠> | +addbot (𝐴𝑑𝑑 𝑏𝑜𝑡𝑠 𝑖𝑛 𝐺𝐶) | +all | +leave",
        "• +mute / +m → +unmute / +um | +muteall → +um",
        "• +ban → +unban",
        "",
        "⚙️ 𝑆𝑈𝐷𝑂, 𝐷𝐸𝐿𝐴𝑌 & 𝑀𝐴𝑆𝑇𝐸𝑅 𝑆𝑇𝑂𝑃",
        "• +sudo / +unsudo (𝑆𝑢𝑑𝑜 𝑎𝑐𝑐𝑒𝑠𝑠)",
        "• +clone / +normal (𝐼𝐷 𝑐𝑙𝑜𝑛𝑒/𝑟𝑒𝑠𝑡𝑜𝑟𝑒) | +delay <𝑠𝑒𝑐> | +ping | +menu",
        "• 🛑 𝑆𝑇𝑂𝑃: +stopall (𝑐ℎ𝑎𝑡)",
        "━━━━━━━━━━━━━━━━━━━━━━",
        "⏱️ *𝐴𝑢𝑡𝑜-𝑑𝑒𝑙𝑒𝑡𝑒𝑠 𝑖𝑛 2𝑚*",
    ]
    return "\n".join(parts)

def load_db() -> dict:
    if os.path.exists(DB_FILE):
        with suppress(Exception):
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    return {}


def save_db(data: dict):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


async def _generate_vn_file(text: str, out_path: str) -> bool:
    clean_txt = (text or "").strip()
    if not clean_txt:
        return False

    # 1. Try edge-tts (neural AI voice) if installed
    with suppress(Exception):
        import edge_tts

        voice = "hi-IN-MadhurNeural" if VN_LANG.lower().startswith("hi") else "en-US-AriaNeural"
        comm = edge_tts.Communicate(clean_txt, voice=voice)
        mp3_tmp = out_path + ".mp3"
        await comm.save(mp3_tmp)
        if os.path.exists(mp3_tmp) and os.path.getsize(mp3_tmp) > 0:
            rc = os.system(f'ffmpeg -y -i "{mp3_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(mp3_tmp)
            if rc == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True

    # 2. Try gTTS if installed
    with suppress(Exception):
        from gtts import gTTS

        mp3_tmp = out_path + ".mp3"
        tts = gTTS(text=clean_txt, lang=VN_LANG, slow=False)
        tts.save(mp3_tmp)
        if os.path.exists(mp3_tmp) and os.path.getsize(mp3_tmp) > 0:
            rc = os.system(f'ffmpeg -y -i "{mp3_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(mp3_tmp)
            if rc == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True
            os.replace(mp3_tmp, out_path)
            return True

    # 3. Fallback to espeak / pyttsx3 if available in Termux
    with suppress(Exception):
        wav_tmp = out_path + ".wav"
        rc1 = os.system(f'espeak -v {VN_LANG} "{clean_txt.replace(chr(34), "")}" -w "{wav_tmp}" >/dev/null 2>&1')
        if rc1 == 0 and os.path.exists(wav_tmp):
            rc2 = os.system(f'ffmpeg -y -i "{wav_tmp}" -c:a libopus -b:a 32k "{out_path}" >/dev/null 2>&1')
            with suppress(Exception):
                os.remove(wav_tmp)
            if rc2 == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True

    return False



one_time_saved_ids: Set[Tuple[str, int, int]] = set()


def _get_ttl_seconds(event) -> Optional[int]:
    msg = getattr(event, "message", None)
    raw_media = getattr(msg, "media", None) if msg else None
    ttl = getattr(raw_media, "ttl_seconds", None) or getattr(msg, "ttl_seconds", None)
    if ttl and int(ttl) > 0:
        return int(ttl)
    return None

async def _do_react(client: TelegramClient, chat_id: int, msg_id: int, emoji: str):
    em = (emoji or "🔥").strip()
    try:
        await client(
            SendReactionRequest(
                peer=chat_id,
                msg_id=msg_id,
                reaction=[ReactionEmoji(emoticon=em)],
                big=False,
            )
        )
    except FloodWaitError as fw:
        await asyncio.sleep(fw.seconds + 1)
    except Exception:
        pass


async def stop_fuck(cid: str, chat_id: int) -> bool:
    task = fuck_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def stop_picspam(cid: str, chat_id: int) -> bool:
    task = picspam_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def stop_fspam(cid: str, chat_id: int) -> bool:
    task = fspam_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


async def _ban_user(client: TelegramClient, chat, target):
    rights = ChatBannedRights(
        until_date=None,
        view_messages=True,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_links=True,
    )
    await client(EditBannedRequest(chat, target, rights))


async def _unban_user(client: TelegramClient, chat, target):
    rights = ChatBannedRights(until_date=None)
    await client(EditBannedRequest(chat, target, rights))


async def _mute_user(client: TelegramClient, chat, target, cid: str, chat_id: int):
    muted_users.setdefault((cid, chat_id), set()).add(int(target.id))
    rights = ChatBannedRights(
        until_date=None,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_links=True,
    )
    with suppress(Exception):
        await client(EditBannedRequest(chat, target, rights))


async def _unmute_user(client: TelegramClient, chat, target, cid: str, chat_id: int):
    s = muted_users.get((cid, chat_id))
    if s:
        s.discard(int(target.id))
    rights = ChatBannedRights(until_date=None)
    with suppress(Exception):
        await client(EditBannedRequest(chat, target, rights))


async def _get_chat_join_target(client: TelegramClient, chat) -> Optional[str]:
    uname = getattr(chat, "username", None)
    if uname:
        return f"https://t.me/{uname}"
    with suppress(Exception):
        res = await client(ExportChatInviteRequest(peer=chat))
        if getattr(res, "link", None):
            return res.link
    return None


async def _join_target(client: TelegramClient, join_target: str):
    clean = join_target.strip()
    m_priv = re.search(r"(?:t\.me|telegram\.me|telegram\.dog)/(?:\+|joinchat/)([a-zA-Z0-9_-]+)", clean, re.IGNORECASE)
    if m_priv:
        await client(ImportChatInviteRequest(m_priv.group(1)))
        return
    if clean.startswith("+"):
        await client(ImportChatInviteRequest(clean[1:]))
        return
    m_pub = re.search(r"(?:t\.me|telegram\.me|telegram\.dog)/([a-zA-Z0-9_]+)", clean, re.IGNORECASE)
    target = m_pub.group(1) if m_pub else clean.lstrip("@")
    from telethon.tl.functions.channels import JoinChannelRequest
    await client(JoinChannelRequest(target))


async def stop_raid(cid: str, chat_id: int) -> bool:
    task = raid_tasks.pop((cid, chat_id), None)
    if not task:
        return False
    if not task.done():
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
    return True


def is_super_id(uid) -> bool:
    return bool(uid) and int(uid) in SUPER_IDS




def _extract_emoji_pack_short_name(raw_val: str) -> str:
    s = (raw_val or "").strip()
    if not s:
        return ""
    m = re.search(r"(?:https?://)?(?:t\.me|telegram\.me|telegram\.dog)/addemoji/([a-zA-Z0-9_]+)", s, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    s = re.sub(r"^(?:https?://)?(?:t\.me|telegram\.me|telegram\.dog)/addemoji/", "", s, flags=re.IGNORECASE)
    return s.strip().lstrip("@").split("/")[0].split("?")[0]


async def _fetch_custom_emoji_pack(client: TelegramClient, pack_input: str) -> dict:
    short_name = _extract_emoji_pack_short_name(pack_input)
    if not short_name:
        raise ValueError("Invalid emoji pack link")
    res = await client(functions.messages.GetStickerSetRequest(
        stickerset=types.InputStickerSetShortName(short_name=short_name),
        hash=0,
    ))
    items = []
    alt_map = {}
    for alt in getattr(res, "packs", []) or []:
        em = getattr(alt, "emoticon", "") or "✨"
        for doc_id in getattr(alt, "documents", []) or []:
            alt_map[int(doc_id)] = em
    for doc in getattr(res, "documents", []) or []:
        doc_id = int(getattr(doc, "id", 0) or 0)
        if not doc_id:
            continue
        em = alt_map.get(doc_id)
        if not em:
            for attr in getattr(doc, "attributes", []) or []:
                if isinstance(attr, types.DocumentAttributeCustomEmoji):
                    em = getattr(attr, "alt", None) or "✨"
                    break
        em = em or "✨"
        items.append({"doc_id": doc_id, "emoji": em})
    if not items:
        raise ValueError("Emoji pack me koi custom emoji nahi mila")
    title = getattr(getattr(res, "set", None), "title", None) or short_name
    return {
        "short_name": short_name,
        "title": title,
        "link": f"https://t.me/addemoji/{short_name}",
        "items": items,
    }


def get_emoji_pack(cid: str) -> Optional[dict]:
    if cid in custom_emoji_packs_by_cid:
        return custom_emoji_packs_by_cid[cid]
    db = load_db()
    info = db.get(cid)
    if isinstance(info, dict) and isinstance(info.get("emoji_pack"), dict):
        pack = info["emoji_pack"]
        if pack.get("items"):
            custom_emoji_packs_by_cid[cid] = pack
            return pack
    return None


def set_emoji_pack(cid: str, pack: Optional[dict]):
    if pack:
        custom_emoji_packs_by_cid[cid] = pack
    else:
        custom_emoji_packs_by_cid.pop(cid, None)
    db = load_db()
    if cid in db and isinstance(db[cid], dict):
        if pack:
            db[cid]["emoji_pack"] = pack
        else:
            db[cid].pop("emoji_pack", None)
        save_db(db)


def _apply_premium_emoji_to_text(cid: str, text: str, count: int = 1) -> Tuple[str, Optional[List[types.TypeMessageEntity]]]:
    pack = get_emoji_pack(cid)
    if not pack or not pack.get("items"):
        return text, None
    chosen_list = [random.choice(pack["items"]) for _ in range(max(1, count))]
    suffix = " " + "".join(x["emoji"] for x in chosen_list)
    entities: List[types.TypeMessageEntity] = []
    cursor_utf16 = len(text.encode("utf-16-le")) // 2 + 1  # +1 for the leading space
    for ch_item in chosen_list:
        em_str = ch_item["emoji"]
        doc_id = int(ch_item["doc_id"])
        em_len_utf16 = len(em_str.encode("utf-16-le")) // 2
        entities.append(types.MessageEntityCustomEmoji(
            offset=cursor_utf16,
            length=em_len_utf16,
            document_id=doc_id,
        ))
        cursor_utf16 += em_len_utf16
    return text + suffix, entities


def _build_prem_message_payload(cid: str, raw_text: str, count: int = 1):
    pack = get_emoji_pack(cid)
    if not pack or not pack.get("items"):
        return raw_text, None
    if count <= 1:
        new_txt, ents = _apply_premium_emoji_to_text(cid, raw_text, count=1)
        if ents and new_txt != raw_text:
            return new_txt, ents
        return raw_text, None

    # For multi-line menus/consoles: append a custom emoji to each non-empty line
    lines = raw_text.split("\n")
    out_lines: List[str] = []
    entities: List[types.TypeMessageEntity] = []
    utf16_offset = 0
    for idx_l, ln in enumerate(lines):
        if ln.strip():
            chosen = random.choice(pack["items"])
            em_str = chosen["emoji"]
            doc_id = int(chosen["doc_id"])
            appended = f"{ln} {em_str}"
            ln_utf16_len = len(ln.encode("utf-16-le")) // 2
            em_utf16_len = len(em_str.encode("utf-16-le")) // 2
            entities.append(types.MessageEntityCustomEmoji(
                offset=utf16_offset + ln_utf16_len + 1,
                length=em_utf16_len,
                document_id=doc_id,
            ))
            out_lines.append(appended)
            sep_utf16_len = 1 if idx_l < len(lines) - 1 else 0
            utf16_offset += len(appended.encode("utf-16-le")) // 2 + sep_utf16_len
        else:
            out_lines.append(ln)
            sep_utf16_len = 1 if idx_l < len(lines) - 1 else 0
            utf16_offset += len(ln.encode("utf-16-le")) // 2 + sep_utf16_len

    return "\n".join(out_lines), entities

def _normalize_bot_list(raw_tokens: List[str]) -> List[str]:
    out: List[str] = []
    seen = set()
    for tok in raw_tokens:
        cleaned = (tok or "").strip().lstrip("@")
        if not cleaned:
            continue
        handle = f"@{cleaned}"
        low = handle.lower()
        if low not in seen:
            seen.add(low)
            out.append(handle)
    return out


def get_saved_bots(cid: str) -> List[str]:
    if cid in saved_bots_by_cid:
        return list(saved_bots_by_cid[cid])
    db = load_db()
    info = db.get(cid)
    bots: List[str] = []
    if isinstance(info, dict) and isinstance(info.get("bots"), list):
        bots = _normalize_bot_list([str(x) for x in info["bots"]])
    saved_bots_by_cid[cid] = bots
    return list(bots)


def set_saved_bots(cid: str, bots: List[str]):
    norm = _normalize_bot_list(bots)
    saved_bots_by_cid[cid] = norm
    db = load_db()
    if cid in db and isinstance(db[cid], dict):
        db[cid]["bots"] = norm
        save_db(db)

def get_sudo_set(cid: str) -> set:
    if cid not in sudo_users:
        db = load_db()
        raw_list = db.get(cid, {}).get("sudo", []) if isinstance(db.get(cid), dict) else []
        sudo_users[cid] = {int(x) for x in raw_list if str(x).lstrip("-").isdigit()}
    return sudo_users[cid]


def save_sudo_set(cid: str, s: set):
    sudo_users[cid] = set(s)
    db = load_db()
    if cid in db and isinstance(db[cid], dict):
        db[cid]["sudo"] = sorted(int(x) for x in s)
        save_db(db)


async def resolve_target(client: TelegramClient, event, arg: str = ""): 
    if event.is_reply:
        rep = await event.get_reply_message()
        if rep and rep.sender_id:
            with suppress(Exception):
                return await client.get_entity(rep.sender_id)
    if arg:
        token = arg.strip().split()[0].lstrip("@")
        with suppress(Exception):
            return await client.get_entity(int(token) if token.lstrip("-").isdigit() else token)
    return None


def bind_userbot(client: TelegramClient, cid: str):
    get_sudo_set(cid)

    async def _send_status(event, text: str, del_sec: int = 3):
        p_txt, p_ents = _build_prem_message_payload(cid, text, count=1)
        pm = None if p_ents else "md"
        if event.out:
            m = await event.edit(p_txt, formatting_entities=p_ents, parse_mode=pm)
        else:
            m = await event.reply(p_txt, formatting_entities=p_ents, parse_mode=pm)
        if del_sec > 0:
            await asyncio.sleep(del_sec)
            with suppress(Exception):
                await m.delete()
        return m

    async def _process_cmd(event, is_sudo_sender: bool):
        raw = (event.raw_text or "").strip()
        if not raw.startswith(PREFIX):
            return
        body = raw[len(PREFIX):].strip()
        if not body:
            return
        parts = body.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""
        chat_id = event.chat_id

        if cmd in ("assualt", "assault"):
            target = await resolve_target(client, event, arg)
            rep = await event.get_reply_message() if event.is_reply else None
            mention = f"[{target.first_name}](tg://user?id={target.id})" if target else ""
            with suppress(Exception):
                await event.delete()
            await stop_raid(cid, chat_id)

            async def _raid_loop():
                pool = [x for x in RAID_LINES if x.strip()] or ["⚡"]
                idx = 0
                while True:
                    line = pool[idx % len(pool)]
                    idx += 1
                    payload = f"{mention} {line}".strip() if mention else line
                    p_txt, p_ents = _build_prem_message_payload(cid, payload, count=1)
                    try:
                        if rep:
                            await client.send_message(chat_id, p_txt, reply_to=rep.id, formatting_entities=p_ents, parse_mode=None if p_ents else "md")
                        else:
                            await client.send_message(chat_id, p_txt, formatting_entities=p_ents, parse_mode=None if p_ents else "md")
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                    await asyncio.sleep(global_delay)

            raid_tasks[(cid, chat_id)] = asyncio.create_task(_raid_loop())

        elif cmd in ("stopassualt", "stopassault"):
            stopped = await stop_raid(cid, chat_id)
            m = await _send_status(event, "Assault stopped." if stopped else "No active assault.")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "purge":
            limit_n = None
            if arg and arg.strip().isdigit():
                limit_n = max(1, int(arg.strip()))
            rep = await event.get_reply_message() if event.is_reply else None
            if event.out:
                with suppress(Exception):
                    await event.delete()

            msg_ids = []
            if rep and rep.id:
                async for m_item in client.iter_messages(chat_id, min_id=rep.id - 1, max_id=event.id + 5, limit=limit_n):
                    msg_ids.append(m_item.id)
            else:
                async for m_item in client.iter_messages(chat_id, limit=limit_n):
                    msg_ids.append(m_item.id)

            if msg_ids:
                purged_total = 0
                for i in range(0, len(msg_ids), 100):
                    batch = msg_ids[i:i + 100]
                    try:
                        await client.delete_messages(chat_id, batch)
                        purged_total += len(batch)
                        await asyncio.sleep(0.2)
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                status_msg = await client.send_message(chat_id, f"🧹 **`{purged_total}` messages purge kar diye!**")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()
            else:
                status_msg = await client.send_message(chat_id, "No messages to purge.")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()

        elif cmd == "delmine":
            limit_n = None
            if arg and arg.strip().isdigit():
                limit_n = max(1, int(arg.strip()))
            if event.out:
                with suppress(Exception):
                    await event.delete()
            mine_ids = []
            async for m_item in client.iter_messages(chat_id, from_user="me", limit=limit_n):
                mine_ids.append(m_item.id)
            if mine_ids:
                deleted_total = 0
                for i in range(0, len(mine_ids), 100):
                    batch = mine_ids[i:i + 100]
                    try:
                        await client.delete_messages(chat_id, batch)
                        deleted_total += len(batch)
                        await asyncio.sleep(0.2)
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                status_msg = await client.send_message(chat_id, f"🗑️ **`{deleted_total}` apna message delete kar diya!**")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()
            else:
                status_msg = await client.send_message(chat_id, "No own messages found.")
                await asyncio.sleep(2)
                with suppress(Exception):
                    await status_msg.delete()

        elif cmd == "clone":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+clone` likho ya `+clone @username / user_id` do,", del_sec=3)
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()

            status_m = await client.send_message(chat_id, "Cloning profile...")
            try:
                if cid not in cloned_backups:
                    me_user = await client.get_me()
                    full_me = await client(functions.users.GetFullUserRequest(me_user.id))
                    cloned_backups[cid] = {
                        "first_name": getattr(me_user, "first_name", "") or "",
                        "last_name": getattr(me_user, "last_name", "") or "",
                        "about": getattr(full_me.full_user, "about", "") or "",
                        "uploaded_photos": [],
                    }

                t_entity = await client.get_entity(target.id)
                full_t = await client(functions.users.GetFullUserRequest(t_entity.id))
                t_first = getattr(t_entity, "first_name", None) or "User"
                t_last = getattr(t_entity, "last_name", "") or ""
                t_about = (getattr(full_t.full_user, "about", "") or "")[:70]

                await client(functions.account.UpdateProfileRequest(
                    first_name=t_first,
                    last_name=t_last,
                ))
                with suppress(Exception):
                    await client(functions.account.UpdateProfileRequest(about=t_about))

                photo_path = f"clone_pfp_{cid}_{int(time.time() * 1000)}.jpg"
                dl_photo = None
                try:
                    dl_photo = await client.download_profile_photo(t_entity, file=photo_path, download_big=True)
                    if dl_photo and os.path.exists(dl_photo):
                        up_file = await client.upload_file(dl_photo)
                        up_res = await client(functions.photos.UploadProfilePhotoRequest(file=up_file))
                        p_obj = getattr(up_res, "photo", None)
                        if p_obj:
                            cloned_backups[cid].setdefault("uploaded_photos", []).append(p_obj)
                finally:
                    if dl_photo and os.path.exists(dl_photo):
                        with suppress(Exception):
                            os.remove(dl_photo)
                    if os.path.exists(photo_path):
                        with suppress(Exception):
                            os.remove(photo_path)

                await status_m.edit(f"Cloned [{t_first}](tg://user?id={t_entity.id})", parse_mode="md")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()
            except Exception as e:
                await status_m.edit(f"❌ Clone failed: `{e}`")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()

        elif cmd == "normal":
            if event.out:
                with suppress(Exception):
                    await event.delete()
            bak = cloned_backups.get(cid)
            if not bak:
                m_err = await client.send_message(chat_id, "No clone backup found. Use +clone first.")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await m_err.delete()
                return

            status_m = await client.send_message(chat_id, "Restoring profile...")
            try:
                await client(functions.account.UpdateProfileRequest(
                    first_name=bak.get("first_name", ""),
                    last_name=bak.get("last_name", ""),
                ))
                with suppress(Exception):
                    await client(functions.account.UpdateProfileRequest(about=(bak.get("about", "") or "")[:70]))

                photos_to_del = list(bak.get("uploaded_photos") or [])
                if photos_to_del:
                    input_photos = []
                    for p_item in photos_to_del:
                        if isinstance(p_item, types.Photo):
                            input_photos.append(types.InputPhoto(
                                id=p_item.id,
                                access_hash=p_item.access_hash,
                                file_reference=p_item.file_reference,
                            ))
                    if input_photos:
                        with suppress(Exception):
                            await client(functions.photos.DeletePhotosRequest(id=input_photos))
                bak["uploaded_photos"] = []

                await status_m.edit("✅ **Profile Wapas Normal Ho Gayi!**")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()
            except Exception as e:
                await status_m.edit(f"❌ Restore failed: `{e}`")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await status_m.delete()

        elif cmd == "ping":
            t0 = time.perf_counter()
            m = await _send_status(event, "⚡ 𝑃𝑖𝑛𝑔𝑖𝑛𝑔...", del_sec=0)
            ms = (time.perf_counter() - t0) * 1000
            hosted_str = _fmt_uptime(HOSTED_START_MAP.get(cid, START_TIME))
            await m.edit(f"Pong: {ms:.2f} ms | Hosted: {hosted_str} | Loop: {LOOP_ENGINE}")
            await asyncio.sleep(5)
            with suppress(Exception):
                await m.delete()

        elif cmd == "reply":
            target = await resolve_target(client, event, arg)
            if not target:
                m = await _send_status(event, "❌ Kisi ke message par **reply** karke `+reply` likho ya `+reply @username` do,")
                await asyncio.sleep(3)
                with suppress(Exception):
                    await m.delete()
                return
            reply_targets[(cid, chat_id)] = target.id
            m = await _send_status(event, f"✅ **1-1 Reply ON** for [{target.first_name}](tg://user?id={target.id}) (`+sr` se band karein)")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "sr":
            existed = reply_targets.pop((cid, chat_id), None)
            m = await _send_status(event, "Reply mode stopped." if existed else "No active reply target.")
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "stopall":
            stopped_r = 0
            for k_cid, k_chat in list(raid_tasks.keys()):
                if k_cid == cid:
                    if await stop_raid(k_cid, k_chat):
                        stopped_r += 1
            stopped_fk = 0
            for k_cid, k_chat in list(fuck_tasks.keys()):
                if k_cid == cid:
                    if await stop_fuck(k_cid, k_chat):
                        stopped_fk += 1
            for k_cid, k_chat in list(fuck_targets.keys()):
                if k_cid == cid:
                    fuck_targets.pop((k_cid, k_chat), None)
                    stopped_fk += 1
            stopped_fs = 0
            for k_cid, k_chat in list(fspam_tasks.keys()):
                if k_cid == cid:
                    if await stop_fspam(k_cid, k_chat):
                        stopped_fs += 1
            stopped_ps = 0
            for k_cid, k_chat in list(picspam_tasks.keys()):
                if k_cid == cid:
                    if await stop_picspam(k_cid, k_chat):
                        stopped_ps += 1
            stopped_s = 0
            for k_cid, k_chat in list(reply_targets.keys()):
                if k_cid == cid:
                    reply_targets.pop((k_cid, k_chat), None)
                    stopped_s += 1
            stopped_cs = 0
            for k_cid, k_chat in list(cslide_targets.keys()):
                if k_cid == cid:
                    cslide_targets.pop((k_cid, k_chat), None)
                    stopped_cs += 1
            stopped_re = 0
            for k_cid, k_chat in list(react_targets.keys()):
                if k_cid == cid:
                    react_targets.pop((k_cid, k_chat), None)
                    stopped_re += 1
            for k_cid, k_chat in list(self_react_emoji.keys()):
                if k_cid == cid:
                    self_react_emoji.pop((k_cid, k_chat), None)
                    stopped_re += 1
            total_stopped = stopped_r + stopped_fk + stopped_fs + stopped_ps + stopped_s + stopped_cs + stopped_re
            m = await _send_status(
                event,
                f"All tasks stopped ({total_stopped})."
                if total_stopped
                else "No active tasks.",
            )
            await asyncio.sleep(3)
            with suppress(Exception):
                await m.delete()

        elif cmd == "sudo":
            if is_sudo_sender:
                return
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+sudo` likho ya `+sudo @username / user_id` do,")
                return
            s = get_sudo_set(cid)
            s.add(int(target.id))
            save_sudo_set(cid, s)
            await _send_status(event, f"✅ **Sudo Added:** [{target.first_name}](tg://user?id={target.id}) (`{target.id}`)")

        elif cmd == "unsudo":
            if is_sudo_sender:
                return
            target = await resolve_target(client, event, arg)
            s = get_sudo_set(cid)
            uid_to_rm = None
            if target:
                uid_to_rm = int(target.id)
            elif arg and arg.strip().lstrip("-").isdigit():
                uid_to_rm = int(arg.strip())
            if uid_to_rm is None:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+unsudo` likho ya `+unsudo @username / user_id` do,")
                return
            existed = uid_to_rm in s
            s.discard(uid_to_rm)
            save_sudo_set(cid, s)
            await _send_status(event, f"🛑 **Sudo Removed:** `{uid_to_rm}`" if existed else f"ℹ️ `{uid_to_rm}` sudo list mein nahi tha,")

        elif cmd == "ero":
            em = (arg.split()[0] if arg.strip() else "🔥")
            self_react_emoji[(cid, chat_id)] = em
            if event.out:
                with suppress(Exception):
                    await event.delete()
            m = await host_bot.send_message(chat_id, f"✅ **Self Auto-React ON** (`{em}`) aapke khudke msgs par (`+er` se band karein)") if False else await _send_status(event, f"✅ **Self Auto-React ON** (`{em}`) aapke khudke msgs par (`+er` se band karein)", del_sec=3)

        elif cmd == "er":
            existed = self_react_emoji.pop((cid, chat_id), None)
            await _send_status(event, f"Self react stopped ({existed})." if existed else "No active self react.", del_sec=3)

        elif cmd == "react":
            em = (arg.split()[0] if arg.strip() else "🔥")
            target = await resolve_target(client, event, "")
            if target:
                react_targets[(cid, chat_id)] = (int(target.id), em)
                await _send_status(event, f"✅ **Auto-React ON** (`{em}`) for [{target.first_name}](tg://user?id={target.id}) (`+stopreact` se band karein)")
                return
            if event.is_reply:
                rep = await event.get_reply_message()
                if rep:
                    if event.out:
                        with suppress(Exception):
                            await event.delete()
                    await _do_react(client, chat_id, rep.id, em)
                    return
            await _send_status(event, "❌ Kisi ke message par **reply** karke `+react 🔥` likho,")

        elif cmd == "stopreact":
            existed = react_targets.pop((cid, chat_id), None)
            await _send_status(event, f"React stopped ({existed[1]})." if existed else "No active react target.")

        elif cmd == "fspam":
            if not event.is_reply:
                await _send_status(event, "❌ Kisi message par **reply** (slide) karke `+fspam` likho,")
                return
            rep = await event.get_reply_message()
            if not rep:
                await _send_status(event, "❌ Reply message nahi mila,")
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()
            await stop_fspam(cid, chat_id)

            async def _fspam_loop():
                while True:
                    try:
                        await client(
                            ForwardMessagesRequest(
                                from_peer=chat_id,
                                id=[rep.id],
                                to_peer=chat_id,
                            )
                        )
                    except FloodWaitError as fw:
                        await asyncio.sleep(fw.seconds + 1)
                    except Exception:
                        pass
                    await asyncio.sleep(global_delay)

            fspam_tasks[(cid, chat_id)] = asyncio.create_task(_fspam_loop())

        elif cmd == "stopfspam":
            stopped = await stop_fspam(cid, chat_id)
            await _send_status(event, "Forward spam stopped." if stopped else "No active forward spam.")

        elif cmd in ("setemoji", "delemoji"):
            if cmd == "delemoji" or (arg or "").strip().lower() in ("clear", "of", "del", "none"):
                set_emoji_pack(cid, None)
                await _send_status(event, "Emoji pack removed.", del_sec=3)
                return
            raw_link = (arg or "").strip()
            if not raw_link:
                cur_p = get_emoji_pack(cid)
                if cur_p:
                    await _send_status(
                        event,
                        f"✨ **Active Pack:** `{cur_p.get('title')}` (`{len(cur_p.get('items', []))}` emojis)\nLink: `{cur_p.get('link')}`",
                        del_sec=5,
                    )
                else:
                    await _send_status(event, "❌ Emoji pack link do! Example: `+setemoji https://t.me/addemoji/PackName`", del_sec=4)
                return
            m_wait = await _send_status(event, "Loading emoji pack...", del_sec=0)
            try:
                pack_data = await _fetch_custom_emoji_pack(client, raw_link)
                set_emoji_pack(cid, pack_data)
                with suppress(Exception):
                    await m_wait.delete()
                await _send_status(
                    event,
                    f"Emoji pack set: `{pack_data['title']}` (`{len(pack_data['items'])}` emojis)",
                    del_sec=4,
                )
            except Exception as e:
                with suppress(Exception):
                    await m_wait.delete()
                await _send_status(event, f"❌ Emoji pack load failed: `{e}`", del_sec=4)

        elif cmd == "setbot":
            raw_arg = (arg or "").strip()
            if not raw_arg:
                cur = get_saved_bots(cid)
                shown = ", ".join(cur) if cur else "None"
                await _send_status(event, f"🤖 **Saved Bots:** `{shown}`\nUse: `+setbot @bot1 @bot2`", del_sec=5)
                return
            if raw_arg.lower() in ("clear", "reset", "none"):
                set_saved_bots(cid, [])
                await _send_status(event, "Saved bots cleared.", del_sec=3)
                return
            tokens = re.split(r"[\s,]+", raw_arg)
            norm_bots = _normalize_bot_list(tokens)
            if not norm_bots:
                await _send_status(event, "❌ Valid bot username do, jaise `+setbot @mybot1 @mybot2`", del_sec=3)
                return
            set_saved_bots(cid, norm_bots)
            await _send_status(event, f"Bots set (`{len(norm_bots)}`): `{' '.join(norm_bots)}`", del_sec=4)

        elif cmd == "addbot":
            bots_to_add = get_saved_bots(cid)
            if arg.strip():
                extra = _normalize_bot_list(re.split(r"[\s,]+", arg.strip()))
                if extra:
                    bots_to_add = extra
            if not bots_to_add:
                await _send_status(event, "Set bots first using +setbot @bot1 @bot2.", del_sec=4)
                return
            chat = await event.get_chat()
            added_ok = 0
            for b_handle in bots_to_add:
                try:
                    b_ent = await client.get_entity(b_handle)
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await client(InviteToChannelRequest(chat, [b_ent]))
                    else:
                        await client(AddChatUserRequest(chat.id, b_ent, fwd_limit=0))
                    added_ok += 1
                except FloodWaitError as fw:
                    await asyncio.sleep(fw.seconds + 1)
                except Exception:
                    pass
                await asyncio.sleep(0.4)
            await _send_status(event, f"Added `{added_ok}/{len(bots_to_add)}` bots", del_sec=4)

        elif cmd == "all":
            chat = await event.get_chat()
            join_lnk = await _get_chat_join_target(client, chat)
            added_cnt = 0
            for other_cid, other_c in list(active_clients.items()):
                if other_cid == cid:
                    continue
                ok_here = False
                with suppress(Exception):
                    me_other = await other_c.get_me()
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await client(InviteToChannelRequest(chat, [me_other]))
                        ok_here = True
                    else:
                        await client(AddChatUserRequest(chat.id, me_other, fwd_limit=0))
                        ok_here = True
                if not ok_here and join_lnk:
                    with suppress(Exception):
                        await _join_target(other_c, join_lnk)
                        ok_here = True
                if ok_here:
                    added_cnt += 1
                await asyncio.sleep(0.5)
            await _send_status(event, f"Added/joined {added_cnt} IDs.")

        elif cmd == "leave":
            chat = await event.get_chat()
            left_cnt = 0
            for other_cid, other_c in list(active_clients.items()):
                if other_cid == cid:
                    continue
                with suppress(Exception):
                    if getattr(chat, "megagroup", False) or getattr(chat, "broadcast", False):
                        await other_c(LeaveChannelRequest(chat))
                    else:
                        await other_c.delete_dialog(chat.id)
                    left_cnt += 1
                await asyncio.sleep(0.4)
            await _send_status(event, f"Left {left_cnt} IDs.")

        elif cmd == "fuck":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+fuck` likho ya `+fuck @username` do,")
                return
            if event.out:
                with suppress(Exception):
                    await event.delete()
            await stop_fuck(cid, chat_id)
            fuck_targets[(cid, chat_id)] = (int(target.id), target.first_name or "User")
            m = await _send_status(
                event,
                f"Armed for [{target.first_name}](tg://user?id={target.id}) (`+sf` to stop)",
                del_sec=4,
            )

        elif cmd == "sf":
            popped_t = fuck_targets.pop((cid, chat_id), None)
            stopped_task = await stop_fuck(cid, chat_id)
            stopped = bool(popped_t) or stopped_task
            await _send_status(event, "Fuck mode stopped." if stopped else "No active fuck target.")

        elif cmd == "cslide":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+cslide <text>` likho (jaise `+cslide Chup Pgl`),")
                return
            custom_txt = arg.strip()
            if not custom_txt:
                await _send_status(event, "❌ Text bhi likho! Example: `+cslide Chup Pgl`")
                return
            cslide_targets[(cid, chat_id)] = (int(target.id), custom_txt)
            await _send_status(
                event,
                f"✅ **Custom Slide ON** for [{target.first_name}](tg://user?id={target.id}) → `{custom_txt}` (`+cs` se band karein)",
            )

        elif cmd == "cs":
            existed = cslide_targets.pop((cid, chat_id), None)
            await _send_status(
                event,
                f"Slide stopped ({existed[1]})." if existed else "No active slide target.",
            )

        elif cmd == "picspam":
            rep = await event.get_reply_message() if event.is_reply else None
            media_src = None
            downloaded_temp = None

            if rep and rep.media:
                downloaded_temp = await client.download_media(rep.media)
                media_src = downloaded_temp
            elif arg.strip():
                media_src = arg.strip().split()[0]
            elif PICSPAM_MEDIA.strip():
                media_src = PICSPAM_MEDIA.strip()

            if not media_src:
                await _send_status(event, "❌ Kisi photo/pic message par **reply** (slide) karke `+picspam` likho,")
                return

            if event.out:
                with suppress(Exception):
                    await event.delete()

            await stop_picspam(cid, chat_id)

            async def _picspam_loop():
                try:
                    while True:
                        try:
                            if rep and not rep.media:
                                await client.send_file(chat_id, media_src, reply_to=rep.id)
                            else:
                                await client.send_file(chat_id, media_src)
                        except FloodWaitError as fw:
                            await asyncio.sleep(fw.seconds + 1)
                        except Exception:
                            pass
                        await asyncio.sleep(global_delay)
                finally:
                    if downloaded_temp and os.path.exists(downloaded_temp):
                        with suppress(Exception):
                            os.remove(downloaded_temp)

            picspam_tasks[(cid, chat_id)] = asyncio.create_task(_picspam_loop())

        elif cmd == "ps":
            stopped = await stop_picspam(cid, chat_id)
            await _send_status(event, "Pic spam stopped." if stopped else "No active pic spam.")

        elif cmd == "vn":
            vn_text = arg.strip()
            if not vn_text and event.is_reply:
                rep_m = await event.get_reply_message()
                if rep_m and rep_m.raw_text:
                    vn_text = rep_m.raw_text.strip()
            if not vn_text:
                await _send_status(event, "❌ Text likho! Jaise: `+vn Chup Pgl`")
                return

            rep = await event.get_reply_message() if event.is_reply else None
            if event.out:
                with suppress(Exception):
                    await event.delete()

            vn_file = f"vn_{cid}_{int(time.time() * 1000)}.ogg"
            ok = await _generate_vn_file(vn_text, vn_file)
            if not ok:
                await client.send_message(
                    chat_id,
                    "❌ AI VN ke liye `pip install gTTS edge-tts` aur `pkg install ffmpeg` check karein,",
                    reply_to=rep.id if rep else None,
                )
                return
            try:
                await client.send_file(
                    chat_id,
                    vn_file,
                    voice_note=True,
                    reply_to=rep.id if rep else None,
                )
            except Exception:
                pass
            finally:
                if os.path.exists(vn_file):
                    with suppress(Exception):
                        os.remove(vn_file)

        elif cmd in ("menu", "help"):
            me_self = await client.get_me()
            cname = getattr(me_self, "first_name", None) or "Dark⌁"
            txt = _build_console_menu(cid, cname)
            prem_txt, prem_ents = _build_prem_message_payload(cid, txt, count=3)
            if event.out:
                m_menu = await event.edit(prem_txt, formatting_entities=prem_ents)
            else:
                m_menu = await event.reply(prem_txt, formatting_entities=prem_ents)
            await asyncio.sleep(120)
            with suppress(Exception):
                await m_menu.delete()
            return

        elif cmd == "delay":
            global global_delay
            if not arg:
                await _send_status(event, f"⏱️ **Global Delay:** `{global_delay}s`\nUse: `+delay 0.5` ya `+delay 2`", del_sec=4)
                return
            try:
                val = float(arg.split()[0])
                if val < 0.1 or val > 60:
                    raise ValueError
                global_delay = val
                await _send_status(event, f"✅ **Sabka Delay updated:** `{val}s`")
            except ValueError:
                await _send_status(event, "❌ Valid number do (`0.1` se `60` ke beech), jaise `+delay 0.5`")

        elif cmd == "ban":
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Kisi ke message par **reply** karke `+ban` likho ya `+ban @username` do,")
                return
            chat = await event.get_chat()
            try:
                await _ban_user(client, chat, target)
                await _send_status(event, f"🔨 **Banned:** [{target.first_name}](tg://user?id={target.id})")
            except Exception as e:
                await _send_status(event, f"❌ Ban failed: `{e}`")

        elif cmd == "unban":
            target = await resolve_target(client, event, arg)
            chat = await event.get_chat()
            if target:
                try:
                    await _unban_user(client, chat, target)
                    await _send_status(event, f"✅ **Unbanned:** [{target.first_name}](tg://user?id={target.id})")
                except Exception as e:
                    await _send_status(event, f"❌ Unban failed: `{e}`")
                return
            if arg and arg.strip().lstrip("-").isdigit():
                uid_num = int(arg.strip())
                try:
                    ent = await client.get_entity(uid_num)
                    await _unban_user(client, chat, ent)
                    await _send_status(event, f"✅ **Unbanned:** `{uid_num}`")
                except Exception as e:
                    await _send_status(event, f"❌ Unban failed: `{e}`")
                return
            await _send_status(event, "❌ Reply karke `+unban` likho ya `+unban @username / user_id` do,")

        elif cmd in ("mute", "m"):
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Reply karke `+mute` / `+m` likho ya `+mute @username` do,")
                return
            chat = await event.get_chat()
            await _mute_user(client, chat, target, cid, chat_id)
            await _send_status(event, f"🔇 **Muted:** [{target.first_name}](tg://user?id={target.id}) (`+um` se unmute)")

        elif cmd == "muteall":
            muteall_chats.add((cid, chat_id))
            await _send_status(event, "🔇 **MuteAll ON** is GC mein! (`+um` se sab unmute)")

        elif cmd in ("unmute", "um"):
            chat = await event.get_chat()
            if cmd == "um" and not arg and not event.is_reply:
                muteall_chats.discard((cid, chat_id))
                m_set = muted_users.pop((cid, chat_id), set())
                unmuted_cnt = len(m_set)
                with suppress(Exception):
                    async for u in client.iter_participants(chat, limit=200):
                        if getattr(u, "default_banned_rights", None) is None:
                            with suppress(Exception):
                                await _unmute_user(client, chat, u, cid, chat_id)
                await _send_status(event, f"🔊 **Sab Unmute Kar Diye!** (`{unmuted_cnt}` muted + GC MuteAll off)")
                return
            target = await resolve_target(client, event, arg)
            if not target:
                await _send_status(event, "❌ Reply karke `+um` / `+unmute` likho ya `+um @username` do,")
                return
            await _unmute_user(client, chat, target, cid, chat_id)
            await _send_status(event, f"🔊 **Unmuted:** [{target.first_name}](tg://user?id={target.id})")

    @client.on(events.NewMessage(outgoing=True))
    async def on_outgoing_self_react(event):
        em = self_react_emoji.get((cid, event.chat_id))
        if not em:
            return
        raw = (event.raw_text or "").strip()
        if raw.startswith(PREFIX):
            cmd_token = raw[len(PREFIX):].strip().split()[0].lower() if raw[len(PREFIX):].strip() else ""
            if cmd_token in ("ero", "er"):
                return
        await _do_react(client, event.chat_id, event.id, em)

    @client.on(events.NewMessage(outgoing=True))
    async def on_outgoing_premium_emoji(event):
        if getattr(event, "media", None):
            return
        raw = event.raw_text or ""
        stripped = raw.strip()
        if not stripped or stripped.startswith(PREFIX):
            return
        if getattr(event, "_prem_emoji_applied", False):
            return
        new_txt, ents = _apply_premium_emoji_to_text(cid, raw, count=1)
        if ents and new_txt != raw:
            with suppress(Exception):
                await event.edit(new_txt, formatting_entities=ents)

    @client.on(events.NewMessage(outgoing=True))
    async def on_outgoing(event):
        await _process_cmd(event, is_sudo_sender=False)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_sudo(event):
        raw = (event.raw_text or "").strip()
        if not raw.startswith(PREFIX):
            return
        if event.sender_id and (is_super_id(event.sender_id) or int(event.sender_id) in get_sudo_set(cid)):
            await _process_cmd(event, is_sudo_sender=True)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_one_time_saver(event):
        if not getattr(event, "media", None):
            return
        ttl = _get_ttl_seconds(event)
        if not ttl:
            return
        dedup_key = (cid, int(event.chat_id or 0), int(event.id or 0))
        if dedup_key in one_time_saved_ids:
            return
        one_time_saved_ids.add(dedup_key)
        if len(one_time_saved_ids) > 3000:
            one_time_saved_ids.clear()

        temp_file = None
        try:
            sender = await event.get_sender()
            s_name = (
                getattr(sender, "first_name", None)
                or getattr(sender, "username", None)
                or str(event.sender_id or "Unknown")
            )
            s_id = getattr(event, "sender_id", None) or "Unknown"
            ext = ".jpg" if getattr(event, "photo", None) else ".mp4"
            temp_file = f"onetime_{cid}_{event.chat_id}_{event.id}_{int(time.time() * 1000)}{ext}"
            downloaded = await client.download_media(event, file=temp_file)
            if downloaded and os.path.exists(downloaded):
                caption = (
                    f"🔥 **1-Time Media Auto-Saved**\n"
                    f"👤 **From:** `{s_name}` (`{s_id}`)\n"
                    f"⏳ **TTL:** `{ttl}s`"
                )
                await client.send_file("me", downloaded, caption=caption)
        except Exception as e:
            print(f"⚠️ 1-time media save failed ({cid}): {e}")
        finally:
            if temp_file and os.path.exists(temp_file):
                with suppress(Exception):
                    os.remove(temp_file)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_react(event):
        rec = react_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, em = rec
        if event.sender_id == target_uid:
            await _do_react(client, event.chat_id, event.id, em)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_mute_enforce(event):
        if event.out:
            return
        is_ma = (cid, event.chat_id) in muteall_chats
        is_mu = bool(event.sender_id and int(event.sender_id) in muted_users.get((cid, event.chat_id), set()))
        if is_ma or is_mu:
            with suppress(Exception):
                await event.delete()

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_fuck(event):
        rec = fuck_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, target_name = rec
        if event.sender_id != target_uid:
            return
        pool = [x for x in FUCK_LINES if x.strip()] or [x for x in RAID_LINES if x.strip()] or ["⚡"]
        mention = f"[{target_name}](tg://user?id={target_uid})"
        for idx in range(4):
            line = pool[idx % len(pool)]
            payload = f"{mention} {line}".strip()
            p_txt, p_ents = _build_prem_message_payload(cid, payload, count=1)
            try:
                await client.send_message(event.chat_id, p_txt, reply_to=event.id, formatting_entities=p_ents, parse_mode=None if p_ents else "md")
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 1)
            except Exception:
                pass
            await asyncio.sleep(0.15)

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_cslide(event):
        rec = cslide_targets.get((cid, event.chat_id))
        if not rec:
            return
        target_uid, custom_txt = rec
        if event.sender_id == target_uid:
            p_txt, p_ents = _build_prem_message_payload(cid, custom_txt, count=1)
            try:
                await event.reply(p_txt, formatting_entities=p_ents)
            except FloodWaitError as fw:
                await asyncio.sleep(fw.seconds + 1)
            except Exception:
                pass

    @client.on(events.NewMessage(incoming=True))
    async def on_incoming_reply(event):
        target_uid = reply_targets.get((cid, event.chat_id))
        if not target_uid or event.sender_id != target_uid:
            return
        pool = [x for x in RAID_LINES if x.strip()] or ["⚡"]
        line = random.choice(pool)
        p_txt, p_ents = _build_prem_message_payload(cid, line, count=1)
        try:
            await event.reply(p_txt, formatting_entities=p_ents)
        except FloodWaitError as fw:
            await asyncio.sleep(fw.seconds + 1)
        except Exception:
            pass




def _get_user_accounts_list(cid: str) -> List[dict]:
    db = load_db()
    info = db.get(cid)
    if not isinstance(info, dict):
        return []
    acc_list: List[dict] = []
    if info.get("session_string"):
        acc_list.append({
            "slot": "primary",
            "name": info.get("name", "Primary"),
            "phone": info.get("phone", ""),
            "api_id": int(info.get("api_id") or API_ID),
            "api_hash": str(info.get("api_hash") or API_HASH),
            "session_string": info["session_string"],
        })
    extras = info.get("extra_accounts")
    if isinstance(extras, list):
        for idx, ex in enumerate(extras, start=1):
            if isinstance(ex, dict) and ex.get("session_string"):
                acc_list.append({
                    "slot": f"extra_{idx}",
                    "extra_index": idx - 1,
                    "name": ex.get("name", f"ID #{idx + 1}"),
                    "phone": ex.get("phone", ""),
                    "api_id": int(ex.get("api_id") or API_ID),
                    "api_hash": str(ex.get("api_hash") or API_HASH),
                    "session_string": ex["session_string"],
                })
    return acc_list


def _save_multi_account_to_db(cid: str, acc_entry: dict):
    db = load_db()
    cur = db.get(cid)
    if not isinstance(cur, dict) or not cur.get("session_string"):
        hosted_ts = float(cur.get("hosted_at") or time.time()) if isinstance(cur, dict) else time.time()
        HOSTED_START_MAP[cid] = hosted_ts
        db[cid] = {
            "name": acc_entry.get("name", "User"),
            "phone": acc_entry.get("phone", ""),
            "api_id": int(acc_entry.get("api_id") or API_ID),
            "api_hash": str(acc_entry.get("api_hash") or API_HASH),
            "hosted_at": hosted_ts,
            "session_string": acc_entry["session_string"],
            "extra_accounts": [],
        }
    else:
        extras = cur.get("extra_accounts")
        if not isinstance(extras, list):
            extras = []
        # Avoid duplicate session_string
        existing_sessions = {x.get("session_string") for x in extras if isinstance(x, dict)}
        if acc_entry["session_string"] != cur.get("session_string") and acc_entry["session_string"] not in existing_sessions:
            extras.append({
                "name": acc_entry.get("name", f"ID #{len(extras) + 2}"),
                "phone": acc_entry.get("phone", ""),
                "api_id": int(acc_entry.get("api_id") or API_ID),
                "api_hash": str(acc_entry.get("api_hash") or API_HASH),
                "session_string": acc_entry["session_string"],
            })
        cur["extra_accounts"] = extras
        db[cid] = cur
    save_db(db)


async def _start_and_bind_client(cid: str, client_key: str, acc_cfg: dict) -> Optional[TelegramClient]:
    sstr = (acc_cfg.get("session_string") or "").strip()
    if not sstr:
        return None
    use_api_id = int(acc_cfg.get("api_id") or API_ID)
    use_api_hash = str(acc_cfg.get("api_hash") or API_HASH)
    old_c = active_clients.pop(client_key, None)
    if old_c:
        with suppress(Exception):
            await old_c.disconnect()
    c = TelegramClient(StringSession(sstr), use_api_id, use_api_hash)
    await c.connect()
    if not await c.is_user_authorized():
        with suppress(Exception):
            await c.disconnect()
        return None
    active_clients[client_key] = c
    bind_userbot(c, cid)
    return c

async def _is_joined_channel(bot_client: TelegramClient, user_id: int) -> bool:
    if not user_id:
        return False
    if int(user_id) in SUPER_IDS:
        return True
    ch = (MUST_JOIN_CHANNEL or "").lstrip("@").strip()
    if not ch:
        return True
    try:
        ent = await bot_client.get_entity(ch)
    except Exception:
        return False

    # Method 1: Direct GetParticipantRequest
    try:
        await bot_client(GetParticipantRequest(channel=ent, participant=int(user_id)))
        return True
    except UserNotParticipantError:
        return False
    except Exception:
        pass

    # Method 2: Fallback GetParticipantsRequest search (works when bot has channel access)
    with suppress(Exception):
        part_res = await bot_client(
            GetParticipantsRequest(
                channel=ent,
                filter=types.ChannelParticipantsSearch(q=""),
                offset=0,
                limit=200,
                hash=0,
            )
        )
        for p_item in getattr(part_res, "users", []) or []:
            if int(getattr(p_item, "id", 0) or 0) == int(user_id):
                return True
        return False

    return False


def _force_join_prompt():
    ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
    text = (
        "🔒 **Channel Join Required**\n\n"
        f"Is Hoster ko use karne ke liye pehle **@{ch}** join karein!\n"
        "Join karne ke baad **✅ Verify Joined** par tap karein:"
    )
    btns = [
        [Button.url(f"📢 Join @{ch}", f"https://t.me/{ch}")],
        [Button.inline("✅ Verify Joined", data="hp_verify_join")],
    ]
    return text, btns

def _build_help_buttons():
    return [
        [
            Button.inline("PicSpam, CrazeMix & FS...", data="hp_cat_spam"),
            Button.inline("Emoji Pack, PFP Sug & W...", data="hp_cat_media"),
        ],
        [
            Button.inline("GC Name Lock & Mute", data="hp_cat_gc"),
            Button.inline("Profile & Delays 💛", data="hp_cat_prof"),
        ],
        [
            Button.inline("Cleanup 🩶", data="hp_cat_clean"),
            Button.inline("Bot Control 💙", data="hp_cat_bot"),
        ],
        [
            Button.inline("Sudo & < Mode (300 Accs) 🩷", data="hp_cat_sudo"),
        ],
        [
            Button.inline("« Back to main menu 💗", data="hp_home"),
        ],
    ]


def get_panel(cid: str, uname: str):
    db_data = load_db()
    is_hosted = cid in db_data
    status = "🟢 ONLINE" if is_hosted else "🔴 OFFLINE"
    ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
    user_accs = _get_user_accounts_list(cid)
    my_id_cnt = len(user_accs)
    total_hosted = sum(
        (1 if v.get("session_string") else 0) + (len(v.get("extra_accounts", [])) if isinstance(v.get("extra_accounts"), list) else 0)
        for v in db_data.values() if isinstance(v, dict)
    )
    epack = get_emoji_pack(cid)
    ep_label = epack.get("title") if isinstance(epack, dict) else "OFF"
    bot_cnt = len(get_saved_bots(cid))

    if is_hosted:
        btns = [
            [Button.inline("🔄 Restart", data="hp_restart"), Button.inline("🛑 Stop & Logout", data="hp_stop")],
            [Button.inline("➕ Multi ID (API+OTP)", data="hp_multi_api"), Button.inline("➕ Multi ID (OTP)", data="hp_multi_otp")],
            [Button.inline(f"👥 My IDs ({my_id_cnt})", data="hp_my_ids"), Button.inline("📖 Help Directory 🤍", data="hp_help")],
            [Button.url(f"📢 Join @{ch}", f"https://t.me/{ch}")],
        ]
    else:
        btns = [
            [Button.inline("🔑 Connect (API + OTP)", data="hp_login_api"), Button.inline("📲 Connect (OTP Only)", data="hp_login_otp")],
            [Button.inline("➕ Multi ID (API+OTP)", data="hp_multi_api"), Button.inline("➕ Multi ID (OTP)", data="hp_multi_otp")],
            [Button.inline("📖 UserBot Help Directory 🤍", data="hp_help")],
            [Button.url(f"📢 Join @{ch}", f"https://t.me/{ch}")],
        ]

    text = (
        "UserBot Help Directory 🤍\n\n"
        f"👤 **{uname}** • 📡 **{status}** • 👥 **Your IDs:** `{my_id_cnt}`\n"
        f"🎛️ **Prefix:** `{PREFIX}` • ⏱️ **Delay:** `{global_delay}s` • 👑 **Total Hosted:** `{total_hosted}`\n"
        f"✨ **Emoji Pack:** `{ep_label}` • 🤖 **Bots:** `{bot_cnt}`\n\n"
        "Select Option Below To View The Commands: 💙"
    )
    return text, btns


async def run_hoster():
    host_bot = TelegramClient("dark_plus_hoster_bot", API_ID, API_HASH)
    await host_bot.start(bot_token=BOT_TOKEN)

    db = load_db()
    for cid, info in db.items():
        if not isinstance(info, dict):
            continue
        try:
            if isinstance(info.get("sudo"), list):
                sudo_users[cid] = {int(x) for x in info["sudo"] if str(x).lstrip("-").isdigit()}
            if isinstance(info.get("bots"), list):
                saved_bots_by_cid[cid] = _normalize_bot_list([str(x) for x in info["bots"]])
            if isinstance(info.get("emoji_pack"), dict) and info["emoji_pack"].get("items"):
                custom_emoji_packs_by_cid[cid] = info["emoji_pack"]
            HOSTED_START_MAP[cid] = float(info.get('hosted_at') or START_TIME)

            acc_items = _get_user_accounts_list(cid)
            for idx_a, acc_item in enumerate(acc_items):
                ckey = cid if idx_a == 0 else f"{cid}_multi_{idx_a}"
                c_started = await _start_and_bind_client(cid, ckey, acc_item)
                if c_started:
                    print(f"✅ Loaded [{ckey}]: {acc_item.get('name', 'User')} ({cid})")
        except Exception as e:
            print(f"⚠️ Boot failed ({cid}): {e}")

    @host_bot.on(events.NewMessage(pattern=r"(?i)^/start$"))
    async def on_start(ev):
        if not ev.is_private:
            return
        if not await _is_joined_channel(host_bot, ev.sender_id):
            fj_txt, fj_btns = _force_join_prompt()
            return await ev.respond(fj_txt, buttons=fj_btns)
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        if not await _is_joined_channel(host_bot, ev.sender_id):
            fj_txt, fj_btns = _force_join_prompt()
            return await ev.respond(fj_txt, buttons=fj_btns)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        print(f"📩 /start from {uname} ({cid})")
        await ev.respond(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_verify_join"))
    async def on_verify_join(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        await ev.answer("✅ Verified!", alert=False)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_home"))
    async def on_home(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
            fj_txt, fj_btns = _force_join_prompt()
            return await ev.edit(fj_txt, buttons=fj_btns)
        await ev.answer()
        cid = str(ev.chat_id)
        login_steps.pop(cid, None)
        login_temp.pop(cid, None)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_help"))
    async def on_hp_help(ev):
        await ev.answer()
        await ev.edit(
            "UserBot Help Directory 🤍\n\nSelect Option Below To View The Commands: 💙",
            buttons=_build_help_buttons(),
        )

    @host_bot.on(events.CallbackQuery(data=re.compile(b"^hp_cat_")))
    async def on_hp_cat(ev):
        await ev.answer()
        cat = ev.data.decode("utf-8", errors="ignore")
        p = PREFIX
        if cat == "hp_cat_spam":
            txt = (
                f"⚔️ **Raids, Slides & Spam**\n\n"
                f"• `{p}assault` → `{p}stopassault` (Raid loop)\n"
                f"• `{p}fuck` → `{p}sf` (4-msg on target reply)\n"
                f"• `{p}fspam` → `{p}stopfspam` (Forward spam)\n"
                f"• `{p}cslide <txt>` → `{p}cs` (Custom slide)\n"
                f"• `{p}reply` → `{p}sr` (1-1 reply loop)\n"
                f"• `{p}picspam` → `{p}ps` (Pic spam)"
            )
        elif cat == "hp_cat_media":
            txt = (
                f"👁️ **Voice, 1-View & Reacts**\n\n"
                f"• `{p}setemoji <link>` / `{p}delemoji` (Premium Emoji Pack)\n• `{p}vn <txt>` (AI Voice Note)\n"
                f"• 1-View Media → Auto-saved to Saved Messages\n"
                f"• `{p}react [emoji]` → `{p}stopreact` (Target react)\n"
                f"• `{p}ero [emoji]` → `{p}er` (Self react)"
            )
        elif cat == "hp_cat_gc":
            txt = (
                f"👥 **GC Bots & Moderation**\n\n"
                f"• `{p}setbot <@bots>` | `{p}addbot` (Add bots in GC)\n"
                f"• `{p}all` | `{p}leave` (Hosted IDs join/leave GC)\n"
                f"• `{p}mute` / `{p}m` → `{p}unmute` / `{p}um`\n"
                f"• `{p}muteall` → `{p}um` | `{p}ban` → `{p}unban`"
            )
        elif cat == "hp_cat_prof":
            txt = (
                f"👤 **Profile & Delays**\n\n"
                f"• `{p}clone` → `{p}normal` (ID clone / restore)\n"
                f"• `{p}delay <sec>` (Loop delay)\n"
                f"• `{p}ping` | `{p}menu` | `{p}stopall`"
            )
        elif cat == "hp_cat_clean":
            txt = (
                f"🧹 **Cleanup**\n\n"
                f"• `{p}delmine` (Delete own messages in chat)\n"
                f"• `{p}purge` (Purge messages in chat)"
            )
        elif cat == "hp_cat_bot":
            txt = (
                f"🤖 **Bot Control**\n\n"
                f"• `{p}setbot <@bots>` (Save bot list)\n"
                f"• `{p}addbot` (Invite saved bots to group)\n"
                f"• Use `/start` buttons for Restart / Stop"
            )
        else:
            txt = (
                f"👑 **Sudo & Master Stop**\n\n"
                f"• `{p}sudo` | `{p}unsudo` (Manage sudo users)\n"
                f"• `{p}stopall` (Stop active chat modes)"
            )
        await ev.edit(txt, buttons=[[Button.inline("« Back to main menu 💗", data="hp_help")]])

    @host_bot.on(events.CallbackQuery(data="hp_multi_api"))
    async def on_multi_api(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "API_ID"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "mode": "multi_api_otp",
            "is_multi": True,
        }
        await ev.edit(
            "➕ **Multi ID (`API + OTP`)**\n\n🔑 Nayi ID ka **`API_ID`** bhejein:",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_multi_otp"))
    async def on_multi_otp(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "PHONE"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "api_id": API_ID,
            "api_hash": API_HASH,
            "mode": "multi_otp",
            "is_multi": True,
        }
        await ev.edit(
            "➕ **Multi ID (`OTP Only`)**\n\n📱 Nayi ID ka **Phone Number** country code ke saath bhejein (e.g. `+919876543210`):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_my_ids"))
    async def on_my_ids(ev):
        await ev.answer()
        cid = str(ev.chat_id)
        accs = _get_user_accounts_list(cid)
        if not accs:
            return await ev.edit(
                "👥 **Aapki koi ID connected nahi hai.**",
                buttons=[
                    [Button.inline("➕ Multi ID (API+OTP)", data="hp_multi_api"), Button.inline("➕ Multi ID (OTP)", data="hp_multi_otp")],
                    [Button.inline("« Back to main menu 💗", data="hp_home")],
                ],
            )
        lines = ["👥 **Aapki Connected IDs:**\n"]
        btns = []
        for idx_i, a_item in enumerate(accs):
            role = "Primary" if idx_i == 0 else f"Extra #{idx_i}"
            lines.append(f"• `{idx_i + 1}.` **{a_item.get('name', 'User')}** (`{role}`) — `{a_item.get('phone', '')}`")
            if idx_i > 0:
                btns.append([Button.inline(f"🗑️ Remove Extra #{idx_i} ({a_item.get('name', 'ID')})", data=f"hp_del_extra_{idx_i - 1}")])
        btns.append([Button.inline("➕ Add Another ID (OTP)", data="hp_multi_otp"), Button.inline("➕ Add ID (API+OTP)", data="hp_multi_api")])
        btns.append([Button.inline("« Back to main menu 💗", data="hp_home")])
        await ev.edit("\n".join(lines), buttons=btns)

    @host_bot.on(events.CallbackQuery(data=re.compile(r"^hp_del_extra_(\d+)$")))
    async def on_del_extra(ev):
        cid = str(ev.chat_id)
        ex_idx = int(ev.data.decode("utf-8").split("_")[-1])
        db_now = load_db()
        info = db_now.get(cid)
        if isinstance(info, dict) and isinstance(info.get("extra_accounts"), list):
            if 0 <= ex_idx < len(info["extra_accounts"]):
                removed = info["extra_accounts"].pop(ex_idx)
                save_db(db_now)
                # Refresh active clients for this cid
                for k_act in [k for k in list(active_clients.keys()) if k == cid or k.startswith(f"{cid}_multi_")]:
                    c_old = active_clients.pop(k_act, None)
                    if c_old:
                        with suppress(Exception):
                            await c_old.disconnect()
                for idx_a, acc_item in enumerate(_get_user_accounts_list(cid)):
                    ckey = cid if idx_a == 0 else f"{cid}_multi_{idx_a}"
                    await _start_and_bind_client(cid, ckey, acc_item)
                await ev.answer(f"🗑️ Removed {removed.get('name', 'ID')}", alert=False)
        sender = await ev.get_sender()
        uname = getattr(sender, "first_name", "User") or "User"
        text, btns = get_panel(cid, uname)
        await ev.edit(text, buttons=btns)

    @host_bot.on(events.CallbackQuery(data="hp_login_api"))
    async def on_login_api(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "API_ID"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "mode": "api_otp",
        }
        await ev.edit(
            "🔑 **Apna `API_ID` bhejein** (numeric):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data=re.compile(r"^hp_login(?:_otp)?$")))
    async def on_login_otp(ev):
        if not await _is_joined_channel(host_bot, ev.sender_id):
            ch = (MUST_JOIN_CHANNEL or "DARKXSIU").lstrip("@").strip()
            return await ev.answer(f"❌ Pehle @{ch} join karein!", alert=True)
        cid = str(ev.chat_id)
        sender = await ev.get_sender()
        login_steps[cid] = "PHONE"
        login_temp[cid] = {
            "name": getattr(sender, "first_name", "User") or "User",
            "api_id": API_ID,
            "api_hash": API_HASH,
            "mode": "otp_only",
        }
        await ev.edit(
            "📱 **Apna Phone Number country code ke saath bhejein** (e.g. `+919876543210`):",
            buttons=[[Button.inline("Cancel", data="hp_home")]],
        )

    @host_bot.on(events.CallbackQuery(data="hp_stop"))
    async def on_stop(ev):
        cid = str(ev.chat_id)
        for k_cid, k_chat in list(raid_tasks.keys()):
            if k_cid == cid:
                await stop_raid(k_cid, k_chat)
        for k_cid, k_chat in list(fuck_tasks.keys()):
            if k_cid == cid:
                await stop_fuck(k_cid, k_chat)
        for k_cid, k_chat in list(fspam_tasks.keys()):
            if k_cid == cid:
                await stop_fspam(k_cid, k_chat)
        for k_cid, k_chat in list(picspam_tasks.keys()):
            if k_cid == cid:
                await stop_picspam(k_cid, k_chat)
        for k_cid, k_chat in list(reply_targets.keys()):
            if k_cid == cid:
                reply_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(cslide_targets.keys()):
            if k_cid == cid:
                cslide_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(react_targets.keys()):
            if k_cid == cid:
                react_targets.pop((k_cid, k_chat), None)
        if cid in active_clients:
            with suppress(Exception):
                await active_clients.pop(cid).disconnect()
        db_now = load_db()
        db_now.pop(cid, None)
        save_db(db_now)
        await ev.edit("🛑 **Userbot Stopped & Session Removed.**", buttons=[[Button.inline("« Back", data="hp_home")]])

    @host_bot.on(events.CallbackQuery(data="hp_restart"))
    async def on_restart(ev):
        cid = str(ev.chat_id)
        info = load_db().get(cid)
        if not info or not info.get("session_string"):
            return await ev.answer("Session not found!", alert=True)
        for k_cid, k_chat in list(raid_tasks.keys()):
            if k_cid == cid:
                await stop_raid(k_cid, k_chat)
        for k_cid, k_chat in list(fuck_tasks.keys()):
            if k_cid == cid:
                await stop_fuck(k_cid, k_chat)
        for k_cid, k_chat in list(fspam_tasks.keys()):
            if k_cid == cid:
                await stop_fspam(k_cid, k_chat)
        for k_cid, k_chat in list(picspam_tasks.keys()):
            if k_cid == cid:
                await stop_picspam(k_cid, k_chat)
        for k_cid, k_chat in list(reply_targets.keys()):
            if k_cid == cid:
                reply_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(cslide_targets.keys()):
            if k_cid == cid:
                cslide_targets.pop((k_cid, k_chat), None)
        for k_cid, k_chat in list(react_targets.keys()):
            if k_cid == cid:
                react_targets.pop((k_cid, k_chat), None)
        if cid in active_clients:
            with suppress(Exception):
                await active_clients.pop(cid).disconnect()
        c = TelegramClient(StringSession(info["session_string"]), int(info.get("api_id") or API_ID), str(info.get("api_hash") or API_HASH))
        await c.connect()
        if await c.is_user_authorized():
            active_clients[cid] = c
            bind_userbot(c, cid)
            await ev.edit("✅ **Userbot Restarted!**", buttons=[[Button.inline("« Back", data="hp_home")]])
        else:
            await ev.edit("❌ **Session expired.**", buttons=[[Button.inline("« Back", data="hp_home")]])

    @host_bot.on(events.NewMessage(incoming=True))
    async def on_pm(ev):
        if not ev.is_private:
            return
        cid = str(ev.chat_id)
        step = login_steps.get(cid)
        if not step:
            return
        raw = (ev.raw_text or "").strip()
        if raw.startswith("/"):
            return

        lock = state_locks.setdefault(cid, asyncio.Lock())
        async with lock:
            step = login_steps.get(cid)
            if not step:
                return
            with suppress(Exception):
                await ev.delete()

            if step == "API_ID":
                clean_id = re.sub(r"[^0-9]", "", raw)
                if not clean_id:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid numeric `API_ID` bhejein:")
                login_temp.setdefault(cid, {})["api_id"] = int(clean_id)
                login_steps[cid] = "API_HASH"
                await host_bot.send_message(ev.chat_id, "🛡️ **Apna `API_HASH` bhejein:**")

            elif step == "API_HASH":
                clean_hash = raw.strip()
                if len(clean_hash) < 10:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid `API_HASH` bhejein:")
                login_temp.setdefault(cid, {})["api_hash"] = clean_hash
                login_steps[cid] = "PHONE"
                await host_bot.send_message(ev.chat_id, "📱 **Apna Phone Number country code ke saath bhejein** (e.g. `+919876543210`):")

            elif step == "PHONE":
                phone = re.sub(r"[^+0-9]", "", raw)
                if not phone:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid phone number bhejein:")
                if not phone.startswith("+"):
                    phone = f"+{phone}"
                temp = login_temp.setdefault(cid, {})
                use_api_id = int(temp.get("api_id") or API_ID)
                use_api_hash = str(temp.get("api_hash") or API_HASH)
                m = await host_bot.send_message(ev.chat_id, "⏳ Sending OTP..,")
                try:
                    c = TelegramClient(StringSession(), use_api_id, use_api_hash)
                    await c.connect()
                    sent = await c.send_code_request(phone)
                    active_clients[cid] = c
                    temp["api_id"] = use_api_id
                    temp["api_hash"] = use_api_hash
                    temp["phone"] = phone
                    temp["hash"] = sent.phone_code_hash
                    login_steps[cid] = "OTP"
                    await m.edit("🔑 **OTP bhejein** (e.g. `1 2 3 4 5`):")
                except Exception as e:
                    login_steps.pop(cid, None)
                    await m.edit(f"❌ Error: `{e}`")

            elif step == "OTP":
                otp = re.sub(r"[^0-9]", "", raw)
                temp = login_temp.get(cid, {})
                c = active_clients.get(cid)
                if not c or not otp:
                    return await host_bot.send_message(ev.chat_id, "❌ Valid OTP digits bhejein:")
                m = await host_bot.send_message(ev.chat_id, "⏳ Verifying OTP..,")
                try:
                    await c.sign_in(phone=temp["phone"], code=otp, phone_code_hash=temp["hash"])
                    me_u = await c.get_me()
                    uname = getattr(me_u, "first_name", None) or temp.get("name", "User")
                    sess_str = c.session.save()
                    new_acc_rec = {
                        "name": uname,
                        "phone": temp["phone"],
                        "api_id": temp.get("api_id", API_ID),
                        "api_hash": temp.get("api_hash", API_HASH),
                        "session_string": sess_str,
                    }
                    if temp.get("is_multi"):
                        _save_multi_account_to_db(cid, new_acc_rec)
                        all_c_now = _get_user_accounts_list(cid)
                        new_slot_idx = max(1, len(all_c_now) - 1)
                        multi_key = f"{cid}_multi_{new_slot_idx}"
                        active_clients[multi_key] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **Multi ID Added:** **{uname}** (`{len(all_c_now)}` total IDs active!)")
                    else:
                        db_now = load_db()
                        hosted_ts = float(db_now.get(cid, {}).get("hosted_at") or time.time())
                        HOSTED_START_MAP[cid] = hosted_ts
                        existing_extras = db_now.get(cid, {}).get("extra_accounts", []) if isinstance(db_now.get(cid), dict) else []
                        db_now[cid] = {
                            "name": uname,
                            "phone": temp["phone"],
                            "api_id": temp.get("api_id", API_ID),
                            "api_hash": temp.get("api_hash", API_HASH),
                            "hosted_at": hosted_ts,
                            "session_string": sess_str,
                            "extra_accounts": existing_extras,
                        }
                        save_db(db_now)
                        active_clients[cid] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **{uname} Userbot Hosted & Online!**")
                except SessionPasswordNeededError:
                    login_steps[cid] = "2FA"
                    await m.edit("🔐 **2FA Password bhejein:**")
                except Exception as e:
                    await m.edit(f"❌ OTP Failed: `{e}`")

            elif step == "2FA":
                temp = login_temp.get(cid, {})
                c = active_clients.get(cid)
                if not c:
                    return
                m = await host_bot.send_message(ev.chat_id, "⏳ Checking 2FA..,")
                try:
                    await c.sign_in(password=raw)
                    me_u = await c.get_me()
                    uname = getattr(me_u, "first_name", None) or temp.get("name", "User")
                    sess_str = c.session.save()
                    new_acc_rec = {
                        "name": uname,
                        "phone": temp["phone"],
                        "api_id": temp.get("api_id", API_ID),
                        "api_hash": temp.get("api_hash", API_HASH),
                        "session_string": sess_str,
                    }
                    if temp.get("is_multi"):
                        _save_multi_account_to_db(cid, new_acc_rec)
                        all_c_now = _get_user_accounts_list(cid)
                        new_slot_idx = max(1, len(all_c_now) - 1)
                        multi_key = f"{cid}_multi_{new_slot_idx}"
                        active_clients[multi_key] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **Multi ID Added:** **{uname}** (`{len(all_c_now)}` total IDs active!)")
                    else:
                        db_now = load_db()
                        hosted_ts = float(db_now.get(cid, {}).get("hosted_at") or time.time())
                        HOSTED_START_MAP[cid] = hosted_ts
                        existing_extras = db_now.get(cid, {}).get("extra_accounts", []) if isinstance(db_now.get(cid), dict) else []
                        db_now[cid] = {
                            "name": uname,
                            "phone": temp["phone"],
                            "api_id": temp.get("api_id", API_ID),
                            "api_hash": temp.get("api_hash", API_HASH),
                            "hosted_at": hosted_ts,
                            "session_string": sess_str,
                            "extra_accounts": existing_extras,
                        }
                        save_db(db_now)
                        active_clients[cid] = c
                        bind_userbot(c, cid)
                        login_steps.pop(cid, None)
                        login_temp.pop(cid, None)
                        await m.edit(f"✅ **{uname} Userbot Hosted & Online!**")
                except Exception as e:
                    await m.edit(f"❌ 2FA Failed: `{e}`")

    me_b = await host_bot.get_me()
    print(f"✅ Clean Plus (+) OTP Hoster Online! Bot: @{getattr(me_b, 'username', None)} (id={me_b.id})")
    await host_bot.run_until_disconnected()


if __name__ == "__main__":
    with suppress(KeyboardInterrupt):
        asyncio.run(run_hoster())
