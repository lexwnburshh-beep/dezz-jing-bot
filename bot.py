import os, sqlite3, random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or 0)
DB_PATH = os.getenv("DATABASE_PATH", "/data/dezz.db")
if not os.path.dirname(DB_PATH):
    DB_PATH = os.path.join(os.getcwd(), DB_PATH)

def db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS users(
        user_id INTEGER PRIMARY KEY, points INTEGER NOT NULL DEFAULT 10)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS prizes(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        stock INTEGER NOT NULL DEFAULT 0, weight INTEGER NOT NULL DEFAULT 1)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        prize TEXT, created_at TEXT)""")
    if conn.execute("SELECT COUNT(*) FROM prizes").fetchone()[0] == 0:
        conn.executemany("INSERT INTO prizes(name,stock,weight) VALUES(?,?,?)", [
            ("Nomor Demo • 0812-0000-0001", 10, 50),
            ("Nomor Demo • 0813-0000-0002", 5, 30),
            ("Hadiah Poin +5", 100, 20)])
    conn.commit()
    return conn

def is_admin(uid): return ADMIN_ID != 0 and uid == ADMIN_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=update.effective_user.id
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id,points) VALUES(?,10)", (uid,))
    kb=[[InlineKeyboardButton("🎲 GACHA (2 poin)", callback_data="gacha"),
         InlineKeyboardButton("💰 Balance", callback_data="balance")],
        [InlineKeyboardButton("📦 Stock Hadiah", callback_data="stock")]]
    await update.message.reply_text(
        "🎰 DEZZ NOKOS GACHA BOT\n\nSelamat datang! Ini versi DEMO: hadiah nomor fiktif, bukan nomor aktif dan tidak dapat menerima OTP.\n\nGunakan tombol di bawah atau perintah /gacha.",
        reply_markup=InlineKeyboardMarkup(kb))

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=update.effective_user.id
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id,points) VALUES(?,10)", (uid,))
        pts=c.execute("SELECT points FROM users WHERE user_id=?", (uid,)).fetchone()["points"]
    await update.effective_message.reply_text(f"💰 Poin kamu: {pts}")

async def stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    with db() as c:
        rows=c.execute("SELECT name,stock FROM prizes ORDER BY id").fetchall()
    msg="📦 STOCK HADIAH DEMO\n\n" + ("\n".join(f"• {r['name']} — {r['stock']} tersedia" for r in rows) if rows else "Belum ada hadiah.")
    await update.effective_message.reply_text(msg)

async def gacha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=update.effective_user.id
    with db() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id,points) VALUES(?,10)", (uid,))
        user=c.execute("SELECT points FROM users WHERE user_id=?", (uid,)).fetchone()
        if user["points"] < 2:
            await update.effective_message.reply_text("Poin belum cukup. Hubungi admin untuk demo tambahan poin.")
            return
        prizes=c.execute("SELECT id,name,stock,weight FROM prizes WHERE stock>0").fetchall()
        if not prizes:
            await update.effective_message.reply_text("Stock hadiah sedang habis.")
            return
        chosen=random.choices(prizes, weights=[max(1,r["weight"]) for r in prizes], k=1)[0]
        c.execute("UPDATE users SET points=points-2 WHERE user_id=?", (uid,))
        c.execute("UPDATE prizes SET stock=stock-1 WHERE id=?", (chosen["id"],))
        if chosen["name"].startswith("Hadiah Poin +"):
            try:
                bonus=int(chosen["name"].split("+")[1])
                c.execute("UPDATE users SET points=points+? WHERE user_id=?", (bonus,uid))
            except Exception: pass
        c.execute("INSERT INTO history(user_id,prize,created_at) VALUES(?,?,?)",
                  (uid,chosen["name"],datetime.utcnow().isoformat()))
        left=c.execute("SELECT points FROM users WHERE user_id=?", (uid,)).fetchone()["points"]
    await update.effective_message.reply_text(f"🎉 GACHA BERHASIL!\n\nHadiah: {chosen['name']}\nPoin tersisa: {left}\n\nCatatan: hadiah nomor hanya data fiktif/demo.")

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("Akses admin ditolak.")
        return
    await update.effective_message.reply_text(
        "🛠 ADMIN\n/addstock Nama hadiah|jumlah|bobot\n/addpoints user_id jumlah\n\nContoh:\n/addstock Nomor Demo Baru|5|20\n/addpoints 123456789 10")

async def addstock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("Akses admin ditolak."); return
    raw=update.effective_message.text.partition(" ")[2]
    try:
        name, qty, weight = raw.rsplit("|",2)
        qty, weight=int(qty), int(weight)
        if not name.strip() or qty<1 or weight<1: raise ValueError()
        with db() as c:
            c.execute("INSERT INTO prizes(name,stock,weight) VALUES(?,?,?)",(name.strip(),qty,weight))
        await update.effective_message.reply_text("Hadiah demo berhasil ditambahkan.")
    except Exception:
        await update.effective_message.reply_text("Format: /addstock Nama hadiah|jumlah|bobot")

async def addpoints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("Akses admin ditolak."); return
    try:
        uid, amount=map(int, context.args[:2])
        if amount<1: raise ValueError()
        with db() as c:
            c.execute("INSERT OR IGNORE INTO users(user_id,points) VALUES(?,10)",(uid,))
            c.execute("UPDATE users SET points=points+? WHERE user_id=?",(amount,uid))
        await update.effective_message.reply_text("Poin demo berhasil ditambahkan.")
    except Exception:
        await update.effective_message.reply_text("Format: /addpoints user_id jumlah")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query
    await q.answer()
    if q.data=="gacha":
        await gacha(update, context)
    elif q.data=="balance":
        await balance(update, context)
    elif q.data=="stock":
        await stock(update, context)

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN belum diatur di Railway Variables.")
    db().close()
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("gacha",gacha))
    app.add_handler(CommandHandler("balance",balance))
    app.add_handler(CommandHandler("stock",stock))
    app.add_handler(CommandHandler("admin",admin))
    app.add_handler(CommandHandler("addstock",addstock))
    app.add_handler(CommandHandler("addpoints",addpoints))
    app.add_handler(CallbackQueryHandler(buttons))
    print("DEZZ NOKOS GACHA BOT berjalan.")
    app.run_polling()

if __name__=="__main__":
    main()
