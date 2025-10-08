import json, random, asyncio, nest_asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ==============================================
# KONFIGURASI
# ==============================================
TOKEN = "MASUKKAN_TOKEN_BOTMU_DI_SINI"
DATA_FILE = "data.json"

ITEM_POOL = [
    "Pedang Legendaris", "Perisai Naga", "Potion Ajaib",
    "Topi Penyihir", "Kucing Mistis", "Orb Kehidupan",
    "Panah Petir", "Jubah Bayangan", "Kristal Cahaya"
]

# ==============================================
# UTILITAS
# ==============================================
def load_data():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def get_user_data(user_id):
    data = load_data()
    if str(user_id) not in data:
        data[str(user_id)] = {"coins": 0, "inventory": []}
    return data

# ==============================================
# COMMAND HANDLERS
# ==============================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎲 Selamat datang di GachaBot!\n"
        "Ketik /gacha untuk mencoba peruntungan.\n"
        "Gunakan /inventory untuk lihat koleksi.\n"
        "Gunakan /sell <item> untuk menjual item ke shop."
    )

async def gacha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = get_user_data(user_id)
    item = random.choice(ITEM_POOL)
    data[str(user_id)]["inventory"].append(item)
    save_data(data)
    await update.message.reply_text(f"✨ Kamu mendapatkan: *{item}*!", parse_mode="Markdown")

async def inventory(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = get_user_data(user_id)
    items = data[str(user_id)]["inventory"]
    coins = data[str(user_id)]["coins"]

    if not items:
        msg = f"💰 Koin: {coins}\nKoleksimu masih kosong. Coba /gacha!"
    else:
        msg = f"💰 Koin: {coins}\n🎒 Koleksi:\n" + "\n".join(f"- {i}" for i in items)
    await update.message.reply_text(msg)

async def sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    data = get_user_data(user_id)
    if len(context.args) == 0:
        await update.message.reply_text("Gunakan format: /sell <nama_item>")
        return

    item_name = " ".join(context.args)
    inv = data[str(user_id)]["inventory"]
    if item_name not in inv:
        await update.message.reply_text("❌ Item tidak ditemukan di inventory.")
        return

    # Harga acak antara 10–50 koin
    price = random.randint(10, 50)
    inv.remove(item_name)
    data[str(user_id)]["coins"] += price
    save_data(data)
    await update.message.reply_text(f"💰 Kamu menjual {item_name} seharga {price} koin!")

async def shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    shop_items = [
        "Batu Permata - 100 koin",
        "Ramuan Langka - 80 koin",
        "Kunci Petualang - 60 koin"
    ]
    msg = "🏪 Shop saat ini menjual:\n" + "\n".join(f"- {i}" for i in shop_items)
    await update.message.reply_text(msg)

# ==============================================
# MAIN
# ==============================================
async def main():
    nest_asyncio.apply()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("gacha", gacha))
    app.add_handler(CommandHandler("inventory", inventory))
    app.add_handler(CommandHandler("sell", sell))
    app.add_handler(CommandHandler("shop", shop))

    print("🤖 GachaBot v1.1 sedang berjalan...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())