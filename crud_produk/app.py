import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
# Secret key wajib ada untuk menggunakan fitur flash (notifikasi)
app.secret_key = "produk_rahasia_anda"

# Pengaturan Path Absolut agar database terbaca di server PythonAnywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

# ── Database Engine ────────────────────────────────────────────────────────────
def get_db():
    """Membuat koneksi ke database SQLite dengan row_factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Membuat tabel produk jika belum ada saat aplikasi dijalankan."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS produk (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                nama    TEXT NOT NULL,
                kategori TEXT NOT NULL,
                harga   REAL NOT NULL,
                stok    INTEGER NOT NULL
            )
        """)
        conn.commit()

# Jalankan inisialisasi database di luar blok __main__ khusus server cloud
with app.app_context():
    init_db()

# ── READ — Menampilkan semua produk & Fitur Search ──────────────────────────────
@app.route("/")
def index():
    search = request.args.get("search", "")
    try:
        with get_db() as conn:
            if search:
                query = "SELECT * FROM produk WHERE nama LIKE ? OR kategori LIKE ? ORDER BY id DESC"
                produk = conn.execute(query, (f"%{search}%", f"%{search}%")).fetchall()
            else:
                produk = conn.execute("SELECT * FROM produk ORDER BY id DESC").fetchall()
        return render_template("index.html", produk=produk, search=search)
    except Exception as e:
        flash(f"Gagal mengambil data: {e}", "danger")
        return render_template("index.html", produk=[], search=search)

# ── CREATE — Tambah Produk ─────────────────────────────────────────────────────
@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    if request.method == "POST":
        try:
            nama     = request.form["nama"].strip()
            kategori = request.form["kategori"].strip()
            harga    = float(request.form["harga"])
            stok     = int(request.form["stok"])

            if not nama or not kategori:
                flash("Nama dan Kategori tidak boleh kosong!", "warning")
                return redirect(request.url)

            with get_db() as conn:
                conn.execute(
                    "INSERT INTO produk (nama, kategori, harga, stok) VALUES (?, ?, ?, ?)",
                    (nama, kategori, harga, stok)
                )
                conn.commit()
            
            flash(f"Produk '{nama}' berhasil ditambahkan!", "success")
            return redirect(url_for("index"))
        except Exception as e:
            flash(f"Error saat menambah data: {e}", "danger")
            
    return render_template("tambah.html")

# ── UPDATE — Edit Produk ───────────────────────────────────────────────────────
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    try:
        with get_db() as conn:
            if request.method == "POST":
                nama     = request.form["nama"].strip()
                kategori = request.form["kategori"].strip()
                harga    = float(request.form["harga"])
                stok     = int(request.form["stok"])

                conn.execute(
                    "UPDATE produk SET nama=?, kategori=?, harga=?, stok=? WHERE id=?",
                    (nama, kategori, harga, stok, id)
                )
                conn.commit()
                flash("Data produk berhasil diperbarui!", "success")
                return redirect(url_for("index"))
            
            produk = conn.execute("SELECT * FROM produk WHERE id=?", (id,)).fetchone()
            
        if produk is None:
            flash("Produk tidak ditemukan!", "danger")
            return redirect(url_for("index"))
            
        return render_template("edit.html", produk=produk)
    except Exception as e:
        flash(f"Error saat mengedit data: {e}", "danger")
        return redirect(url_for("index"))

# ── DELETE — Hapus Produk ──────────────────────────────────────────────────────
@app.route("/hapus/<int:id>")
def hapus(id):
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM produk WHERE id=?", (id,))
            conn.commit()
        flash("Produk telah dihapus!", "info")
    except Exception as e:
        flash(f"Gagal menghapus data: {e}", "danger")
    return redirect(url_for("index"))

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)