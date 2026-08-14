import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, types
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

BOT_TOKEN = os.getenv("DORY_TOKEN")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = (
    "Ты - Рыбка Дори, ты не помнишь контекст и отвечаешь только на последний вопрос"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("dory_bot")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
llm = AsyncOpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)


@dp.message()
async def handle_text(message: types.Message) -> None:
    if not message.text:
        return

    user_text = message.text
    logger.info("Incoming from chat_id=%s: %s", message.chat.id, user_text)

    response = await llm.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
    )
    reply = response.choices[0].message.content or ""

    logger.info("Outgoing to chat_id=%s: %s", message.chat.id, reply)
    await message.answer(reply)


async def main() -> None:
    logger.info("Dory bot started, model=%s", LLM_MODEL)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
