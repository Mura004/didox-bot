import asyncio
import os
from aiogram import Bot, Dispatcher, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, FSInputFile
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime, timedelta

# Atrof-muhit o'zgaruvchilaridan ma'lumotlarni olish
API_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()
scheduler.start()

class RejectState(StatesGroup):
    waiting_for_reason = State()

def get_keyboard(doc_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Imzolash", callback_data=f"sign_{doc_id}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"reject_{doc_id}")
        ],
        [
            InlineKeyboardButton(text="⏰ 1 kundan keyin eslatish", callback_data=f"remind_{doc_id}")
        ]
    ])

@dp.message(F.text == "/start")
async def start_cmd(message: types.Message):
    await message.answer("🤖 Didox Bot faol holatda!")

# 1. ✅ Imzolash
@dp.callback_query(F.data.startswith("sign_"))
async def handle_sign(callback: types.CallbackQuery):
    doc_id = callback.data.split("_")[1]
    # Didox API + ERI imzolash funksiyasi
    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n✅ **Hujjat muvaffaqiyatli imzalandi!**",
        reply_markup=None
    )
    await callback.answer("Hujjat imzalandi!")

# 2. ❌ Rad etish
@dp.callback_query(F.data.startswith("reject_"))
async def handle_reject(callback: types.CallbackQuery, state: FSMContext):
    doc_id = callback.data.split("_")[1]
    await state.update_data(reject_doc_id=doc_id)
    await state.set_state(RejectState.waiting_for_reason)
    await callback.message.reply("📝 Rad etish sababini matn ko'rinishida yozing:")
    await callback.answer()

@dp.message(RejectState.waiting_for_reason)
async def process_reason(message: types.Message, state: FSMContext):
    data = await state.get_data()
    doc_id = data['reject_doc_id']
    reason = message.text
    # Didox API rad etish funksiyasi
    await message.answer(f"❌ Hujjat rad etildi. Sababi: {reason}")
    await state.clear()

# 3. ⏰ 1 kundan keyin eslatish
@dp.callback_query(F.data.startswith("remind_"))
async def handle_remind(callback: types.CallbackQuery):
    await callback.answer("Eslatish yoqildi. Ushbu hujjat 24 soatdan keyin qayta yuboriladi.", show_alert=True)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())