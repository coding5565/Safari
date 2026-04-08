import aiosqlite
import json
from config import DB_PATH


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS olympiads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date TEXT,
                price INTEGER DEFAULT 0,
                location TEXT,
                limit_count INTEGER DEFAULT 0,
                subjects TEXT DEFAULT '[]',
                categories TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER,
                full_name TEXT,
                phone TEXT,
                school TEXT,
                subject TEXT,
                category TEXT,
                status TEXT DEFAULT 'pending',
                olympiad_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (olympiad_id) REFERENCES olympiads(id)
            )
        """)
        await db.commit()


# ─── Olympiad CRUD ────────────────────────────────────────────────────────────

async def create_olympiad(name, date, price, location, limit_count, subjects, categories):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "INSERT INTO olympiads (name, date, price, location, limit_count, subjects, categories) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, date, price, location, limit_count, json.dumps(subjects), json.dumps(categories))
        )
        await db.commit()
        return cur.lastrowid


async def get_all_olympiads():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM olympiads ORDER BY created_at DESC")
        return await cur.fetchall()


async def get_olympiad(oid):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM olympiads WHERE id=?", (oid,))
        return await cur.fetchone()


async def delete_olympiad(oid):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM olympiads WHERE id=?", (oid,))
        await db.execute("DELETE FROM participants WHERE olympiad_id=?", (oid,))
        await db.commit()


async def update_olympiad(oid, **kwargs):
    if not kwargs:
        return
    fields, values = [], []
    for k, v in kwargs.items():
        if k in ("subjects", "categories") and isinstance(v, list):
            v = json.dumps(v)
        fields.append(f"{k}=?")
        values.append(v)
    values.append(oid)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE olympiads SET {', '.join(fields)} WHERE id=?", values)
        await db.commit()


# ─── Participant CRUD ─────────────────────────────────────────────────────────

async def create_participant(telegram_id, full_name, phone, school, subject, category, olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT limit_count FROM olympiads WHERE id=?", (olympiad_id,))
        row = await cur.fetchone()
        limit = row[0] if row else 0

        cur2 = await db.execute(
            "SELECT COUNT(*) FROM participants WHERE olympiad_id=? AND status='accepted'", (olympiad_id,)
        )
        accepted = (await cur2.fetchone())[0]

        status = "accepted" if (limit == 0 or accepted < limit) else "rejected"

        cur3 = await db.execute(
            "INSERT INTO participants (telegram_id, full_name, phone, school, subject, category, status, olympiad_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (telegram_id, full_name, phone, school, subject, category, status, olympiad_id)
        )
        await db.commit()
        return cur3.lastrowid, status


async def get_participants(olympiad_id, offset=0, limit=10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM participants WHERE olympiad_id=? ORDER BY id DESC LIMIT ? OFFSET ?",
            (olympiad_id, limit, offset)
        )
        return await cur.fetchall()


async def get_participants_count(olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM participants WHERE olympiad_id=?", (olympiad_id,))
        return (await cur.fetchone())[0]


async def get_participant(pid):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM participants WHERE id=?", (pid,))
        return await cur.fetchone()


async def get_statistics(olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        total = (await (await db.execute("SELECT COUNT(*) FROM participants WHERE olympiad_id=?", (olympiad_id,))).fetchone())[0]
        accepted = (await (await db.execute("SELECT COUNT(*) FROM participants WHERE olympiad_id=? AND status='accepted'", (olympiad_id,))).fetchone())[0]
        rejected = (await (await db.execute("SELECT COUNT(*) FROM participants WHERE olympiad_id=? AND status='rejected'", (olympiad_id,))).fetchone())[0]
        cur = await db.execute("SELECT limit_count FROM olympiads WHERE id=?", (olympiad_id,))
        row = await cur.fetchone()
        limit = row[0] if row else 0
        remaining = max(0, limit - accepted) if limit > 0 else "∞"
        return {"total": total, "accepted": accepted, "rejected": rejected, "remaining": remaining}


async def get_all_participants_for_export(olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM participants WHERE olympiad_id=? ORDER BY id", (olympiad_id,))
        return await cur.fetchall()


async def get_accepted_telegram_ids(olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT telegram_id FROM participants WHERE olympiad_id=? AND status='accepted'", (olympiad_id,)
        )
        return [r[0] for r in await cur.fetchall()]


async def check_already_registered(telegram_id, olympiad_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id FROM participants WHERE telegram_id=? AND olympiad_id=?", (telegram_id, olympiad_id)
        )
        return await cur.fetchone() is not None
