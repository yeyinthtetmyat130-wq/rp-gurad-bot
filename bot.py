import asyncio
import os
import re
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

BOT_TOKEN = os.getenv("BOT_TOKEN")

# RP ထုတဲ့အခါ သုံးလေ့ရှိတဲ့ pattern / keyword များ
RP_PATTERNS = [
    r"\*[^*]+\*",        # *action*
    r"\([^()]{2,}\)",     # (action)
    r"\[[^\[\]]{2,}\]",   # [action]
]
RP_KEYWORDS = ["rp", "roleplay"]

dp = Dispatcher()


def is_rp_message(text: str) -> bool:
    lowered = text.lower()
    if any(re.search(r"\b" + re.escape(kw) + r"\b", lowered) for kw in RP_KEYWORDS):
        return True
    return any(re.search(pattern, text) for pattern in RP_PATTERNS)


@dp.message(F.chat.type.in_({"group", "supergroup"}), F.text)
async def guard_rp(message: Message, bot: Bot):
    if not message.from_user:
        return

    # Admin များကို ချန်ထားရန်
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    if member.status in {"administrator", "creator"}:
        return

    if is_rp_message(message.text):
        try:
            await message.delete()
            warn_msg = await message.answer(
                f"⚠️ {message.from_user.mention_html()} ဤ Group တွင် RP ထုခြင်းကို ခွင့်မပြုပါ။",
                parse_mode="HTML",
            )
            await asyncio.sleep(5)
            await warn_msg.delete()
        except Exception as e:
            print(f"Error: {e}")


async def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")
    bot = Bot(token=BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
