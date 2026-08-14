import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
from openai import AsyncOpenAI

from database import clear_history, load_history, save_message

load_dotenv()

BOT_TOKEN = os.getenv("NEMO_TOKEN")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = (
    "Ты - Рыбка Немо, ты помнишь контекст диалога. Отвечай осмысленно. "
    "У тебя есть долгосрочная память. История диалога ниже — это твоя сохранённая память. "
    "Никогда не говори, что ты не можешь запомнить или не помнишь. "
    "Отвечай строго на основе истории, если ответ есть в ней."
)

ROLE_LABELS = {
    "user": "Пользователь",
    "assistant": "Ассистент",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("nemo_bot")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
llm = AsyncOpenAI(api_key=LLM_API_KEY, base_url=LLM_BASE_URL)


def build_system_prompt(history: list[dict]) -> str:
    if not history:
        return SYSTEM_PROMPT

    formatted = "\n".join(
        f"{ROLE_LABELS.get(item['role'], item['role'])}: {item['content']}"
        for item in history
    )
    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"Ниже история предыдущего диалога, учитывай её:\n{formatted}"
    )


@dp.message(Command("reset"))
async def reset_memory(message: types.Message) -> None:
    user_id = message.from_user.id
    clear_history(user_id)
    logger.info("History cleared for user_id=%s", user_id)
    await message.answer("✅ Память очищена. Начинаем с чистого листа!")


@dp.message()
async def handle_text(message: types.Message) -> None:
    if not message.text:
        return

    user_id = message.from_user.id
    user_text = message.text
    logger.info("Incoming from user_id=%s: %s", user_id, user_text)

    history = load_history(user_id)
    logger.info("Loaded %s messages from DB for user_id=%s", len(history), user_id)

    messages = [
        {"role": "system", "content": build_system_prompt(history)},
        {"role": "user", "content": user_text},
    ]

    response = await llm.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
    )
    response_text = response.choices[0].message.content or ""

    save_message(user_id, "user", user_text)
    logger.info("Saved to DB for user_id=%s role=%s", user_id, "user")
    save_message(user_id, "assistant", response_text)
    logger.info("Saved to DB for user_id=%s role=%s", user_id, "assistant")

    logger.info("Outgoing to user_id=%s: %s", user_id, response_text)
    await message.answer(response_text)


async def main() -> None:
    logger.info("Nemo bot started, model=%s", LLM_MODEL)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
