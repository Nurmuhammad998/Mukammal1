import asyncio
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not BOT_TOKEN or not GEMINI_API_KEY:
    raise ValueError("BOT_TOKEN va GEMINI_API_KEY topilmadi! .env faylni tekshiring.")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
client = genai.Client(api_key=GEMINI_API_KEY)

qoida = (
    "Foydalanuvchi nima so'rasa, hech qanday ortiqcha savol bermasdan, "
    "kirish va xulosa so'zlarisiz to'g'ridan-to'g'ri tayyor natijani chiqarib ber."
)

PREFIX_MAP = {
    "btn_rasm": "rasm:",
    "btn_oyin": "o'yin:",
    "btn_malumot": "ma'lumot:",
}


async def ask_ai(prompt: str) -> str:
    response = await client.aio.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=qoida),
    )
    return (response.text or "").strip()


def build_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Rasm", callback_data="btn_rasm"),
                InlineKeyboardButton(text="O'yin", callback_data="btn_oyin"),
                InlineKeyboardButton(text="Ma'lumot", callback_data="btn_malumot"),
            ]
        ]
    )


@dp.message(Command("start", "menyu"))
async def cmd_menyu(message: Message) -> None:
    await message.answer("Bo'limni tanlang:", reply_markup=build_menu_keyboard())


@dp.callback_query(F.data.in_(PREFIX_MAP.keys()))
async def on_menu_button(callback: CallbackQuery) -> None:
    prefix = PREFIX_MAP.get(callback.data or "")
    if not prefix or not callback.message:
        return
    await callback.answer()
    await callback.message.answer(prefix)


@dp.message(F.text)
async def handle_message(message: Message) -> None:
    text = (message.text or "").strip()
    if not text:
        return
    try:
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
        answer = await ask_ai(text)
        await message.reply(answer or "Bo'sh javob qaytdi.")
    except Exception as e:
        await message.reply(f"Xatolik yuz berdi: {e}")


async def main() -> None:
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())