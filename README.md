# ✨ Career & Healing Bot - Pendamping Kaum Rebahan

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Discord.py](https://img.shields.io/badge/library-discord.py-v2.0-orange.svg)](https://discordpy.readthedocs.io/)
[![AI Engine](https://img.shields.io/badge/AI-Google%20Gemini%202.5%20Flash-brightgreen.svg)](https://aistudio.google.com/)
[![Database](https://img.shields.io/badge/database-SQLite3-lightgrey.svg)](https://www.sqlite.org/)

Sebuah bot Discord multi-fungsi yang dirancang khusus untuk menemani kaum rebahan. Bot ini mengintegrasikan kecerdasan buatan **Google Gemini 2.5 Flash** untuk fitur obrolan dinamis, sistem manajemen database **SQLite3** untuk menyimpan profil dan skor game, serta berbagai fitur interaktif lainnya mulai dari konsultasi karir hingga rekomendasi tontonan estetis.

---

## 🚀 Fitur Utama

Bot ini dilengkapi dengan berbagai perintah interaktif yang dibagi menjadi beberapa kategori:

### 🧠 1. AI Chatbot (Powered by Gemini 2.5 Flash)
*   **`!chat [pesan]`**: Mengobrol secara dinamis dan asyik dengan AI yang santai, suportif, dan ramah lingkungan untuk kaum rebahan.

### 💼 2. Konsultasi Jalur Karir Masa Depan
*   **`!karir`**: Menu interaktif menggunakan Discord Dropdown Select untuk memilih bidang minat (Teknologi, Kreatif, Data & AI, Komunitas, Riset & Hardware).
*   Fitur tombol **"Gak Suka? Cari yang lain"** (*Re-roll button*) untuk mengacak ulang rekomendasi pekerjaan di kategori yang sama secara instan.

### 🎮 3. Game Asah Otak & Leaderboard (Mode Healing)
*   **`!main2048`**: Memainkan game legendaris 2048 langsung di dalam *chat* Discord menggunakan komponen tombol interaktif (Atas, Bawah, Kiri, Kanan).
*   **Tombol Simpan Rekor**: Menyimpan skor tertinggi langsung ke database lokal.
*   **`!topscore`**: Menampilkan papan peringkat (Leaderboard) 5 besar pemain dengan skor tertinggi di server.

### 🎬 4. Rekomendasi Tontonan (Metime)
*   **`!metime [genre]`**: Memberikan rekomendasi Drama China (Dracin) atau film estetik secara acak beserta sinopsis, genre, dan langsung menyematkan *link* playlist video/trailer-nya.

### 🪪 5. Profil Digital & Informasi
*   **`!profil`**: Menampilkan ID Card digital pengguna yang berisi Gelar Kehormatan berdasarkan skor game, Rekor Poin 2048, dan Minat Karir terakhir yang dipilih.
*   **`!help`**: Menampilkan daftar menu bantuan yang rapi menggunakan Discord Embed.

---

## 🛠️ Tech Stack & Arsitektur

*   **Language:** Python 3.x
*   **API Wrapper:** `discord.py` (Versi modern dengan dukungan Komponen UI seperti Button dan Select Menu)
*   **AI Integration:** `google-generativeai` (Gemini 2.5 Flash API)
*   **Database:** SQLite3 (Arsitektur 4 tabel otomatis: `career_data`, `dracin_recommendations`, `leaderboard`, dan `user_profiles`)
*   **Environment Manager:** `python-dotenv` (Keamanan *local variables*)

---

## 📦 Cara Instalasi dan Menjalankan Bot

Jika ingin menjalankan proyek ini di lingkungan lokal Anda, ikuti langkah-langkah berikut:

### 1. Kloning Repositori
```bash
git clone [https://github.com/vynzqx/career-healing-bot.git](https://github.com/vynzqx/career-healing-bot.git)
cd career-healing-bot