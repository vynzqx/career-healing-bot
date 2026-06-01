import discord
from discord.ext import commands, tasks
import sqlite3
import os
from dotenv import load_dotenv
import random
import itertools
import google.generativeai as genai

# Muat variabel dari file .env
load_dotenv()

# Konfigurasi Intents
intents = discord.Intents.default()
intents.message_content = True

# Inisialisasi Bot (Hapus help bawaan)
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# ==========================================
# FUNGSI DATABASE (VERSI V4)
# ==========================================
def setup_database():
    conn = sqlite3.connect('rebahan_v4.db') 
    cursor = conn.cursor()
    
    # Membuat 4 tabel utama
    cursor.execute('''CREATE TABLE IF NOT EXISTS career_data (id INTEGER PRIMARY KEY AUTOINCREMENT, kategori TEXT, profesi TEXT, deskripsi TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS dracin_recommendations (id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT, genre TEXT, sinopsis TEXT, video_url TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS leaderboard (user_id INTEGER PRIMARY KEY, username TEXT, high_score INTEGER)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS user_profiles (user_id INTEGER PRIMARY KEY, username TEXT, last_career TEXT)''')
    
    # Masukkan Data Karir
    cursor.execute("SELECT COUNT(*) FROM career_data")
    if cursor.fetchone()[0] < 15:
        cursor.execute("DELETE FROM career_data")
        contoh_karir = [
            ('Teknologi', 'Software Engineer', 'Merancang dan membangun aplikasi masa depan. Cocok buat yang suka ngoding!'),
            ('Teknologi', 'Cybersecurity Analyst', 'Menjadi pahlawan digital yang melindungi sistem dari hacker dan pencurian data.'),
            ('Teknologi', 'Cloud Architect', 'Membangun infrastruktur server di internet. Pekerjaan bergaji sangat tinggi!'),
            ('Teknologi', 'Python Automation Engineer', 'Membangun sistem otomatisasi tugas dan simulasi tingkat lanjut menggunakan Python.'),
            ('Teknologi', 'C/C++ Systems Programmer', 'Fokus pada performa sistem tingkat rendah, algoritma komputasi, dan arsitektur memori.'),
            ('Kreatif', 'UI/UX Designer', 'Mendesain tampilan aplikasi agar cantik dan mudah digunakan. Cocok untuk jiwa seni!'),
            ('Kreatif', 'Game Animator', 'Menghidupkan karakter 2D/3D di dalam dunia game agar pergerakannya mulus.'),
            ('Kreatif', 'Digital Illustrator', 'Menggambar ilustrasi visual untuk buku, komik, atau kampanye media sosial.'),
            ('Kreatif', 'Graphic Designer', 'Menciptakan estetika digital, desain poster, dan manipulasi tekstur visual bergaya retro.'),
            ('Data & AI', 'Data Scientist', 'Menganalisis data raksasa untuk menemukan pola tersembunyi. Pekerjaan idaman abad ke-21!'),
            ('Data & AI', 'Machine Learning Engineer', 'Melatih dan mengintegrasikan model kecerdasan buatan.'),
            ('Data & AI', 'Business Intelligence', 'Mengubah data perusahaan yang rumit menjadi grafik yang mudah dipahami.'),
            ('Komunitas & Platform', 'Discord Bot Developer', 'Mengembangkan bot interaktif dengan integrasi database SQLite, bahasa pemrograman, dan fitur audio/musik.'),
            ('Komunitas & Platform', 'Community Manager', 'Menjaga dan mengembangkan komunitas online agar tetap sehat, aktif, dan seru.'),
            ('Riset & Hardware', 'Drone Software Engineer', 'Merancang integrasi AI dan sistem navigasi lintas disiplin untuk pengembangan penerbangan drone skala kecil.'),
            ('Riset & Hardware', 'IoT Solutions Architect', 'Menghubungkan perangkat keras sehari-hari ke internet agar menjadi perangkat pintar.')
        ]
        cursor.executemany('''INSERT INTO career_data (kategori, profesi, deskripsi) VALUES (?, ?, ?)''', contoh_karir)
        
    # Masukkan Data Dracin
    cursor.execute("SELECT COUNT(*) FROM dracin_recommendations")
    if cursor.fetchone()[0] == 0:
        contoh_dracin = [
            ('My Journey to You (Yun Zhi Yu)', 'Wuxia, Fantasy, Dark Romance', 'Kisah gelap dan estetik tentang seorang pembunuh bayaran yang menyusup ke kediaman keluarga Gong. Tian Jiarui tampil luar biasa sebagai Gong Yuanzhi!', 'https://youtube.com/playlist?list=PLlCrV9TCfzMYjRlJCuZTuM0CviFWEDEWr&si=ZZ9ZcXItNGdQpPKd'),
            ('Fangs of Fortune (Da Meng Gui Li)', 'Fantasy, Mystery, Action', 'Petualangan siluman dan manusia di dunia fantasi kuno yang memukau. Visualnya super estetik dan Tian Jiarui sangat mempesona sebagai Zhuo Yichen!', 'https://youtu.be/Fst5FmNGT0A?si=K5KOCTKy1INZ1w_T'),
            ('Veil of Shadows (Yue Lin Qi Ji)', 'Wuxia, Fantasy, Mystery', 'Drama fantasi terbaru! Tim pemburu siluman terjebak konspirasi tiga dunia. Tian Jiarui super keren meranin identitas ganda: Ji Ling dan Dewa Naga Chiwen!', 'https://youtu.be/DGBToTQnKA8?si=vJA_0X0oC0w2J2sF'),
            ('Till The End of The Moon', 'Xianxia, Fantasy, Romance', 'Kisah cinta tragis dan epik antara dewa iblis yang kejam dan wanita yang dikirim ke masa lalu untuk mencegah kebangkitannya.', 'https://youtu.be/wvNFkA7dzbs?si=5vC1RjP1CI-6ukzS'),
            ('Hidden Love', 'Romance, Youth, Comedy', 'Cerita manis tentang seorang gadis yang menyukai teman kakaknya sejak kecil. Sangat ringan dan bikin senyum-senyum sendiri!', 'https://youtube.com/playlist?list=PLADbhCPI8Be7aHFv40RVGQv9NabkTBigw&si=jnWMFErfMHuYAmaw'),
            ('When I Fly Towards You', 'Youth, Romance, School', 'Sangat ringan dan lucu! Mengisahkan persahabatan dan cinta monyet masa SMA yang bikin nostalgia dan hangat di hati.', 'https://youtu.be/au0HaVTfR3g?si=_CHsmZB03BUY0sBe'),
            ('Meet Yourself', 'Slice of Life, Romance, Healing', 'Cocok banget buat kaum rebahan yang butuh healing! Menceritakan wanita karir yang burnout dan pindah ke desa yang damai.', 'https://youtube.com/playlist?list=PL6xVgUZ4UP2MTlX8nv9yPdX2zlTMSYgV9&si=3LJSuv4vi7Xh9zhV'),
            ('Reset', 'Thriller, Sci-Fi, Mystery', 'Dua orang terjebak dalam lingkaran waktu (time loop) di dalam sebuah bus yang akan meledak. Super menegangkan dari awal sampai akhir!', 'https://youtu.be/ogzO37RhG2U?si=Kkz_AzDzUB92v70s'),
            ('Strange Tales of Tang Dynasty', 'Mystery, Adventure, Horror', 'Sepasang detektif memecahkan berbagai kasus supranatural yang menyeramkan di zaman Dinasti Tang. Sangat creepy dan seru!', 'https://youtu.be/oAh7PXSZDE0?si=YCXb4zhznjPkxtAg'),
            ('The Spirealm', 'Horror, Thriller, Fantasy', 'Dua pria harus bertahan hidup dengan melewati berbagai pintu yang berisi dunia horor dan teka-teki mematikan.', 'https://youtu.be/6uopCcCWQXw?si=niR61QaitOw53J9V'),
            ('The Lost Tomb', 'Adventure, Action, Mystery', 'Petualangan seru para pemburu makam kuno dalam memecahkan teka-teki kutukan sejarah. Penuh aksi dan jebakan mematikan!', 'https://youtu.be/VDPS-LM3pWA?si=iQe5W4UvGoukU6Ii'),
            ('The Wandering Earth', 'Sci-Fi, Action, Movie', 'Film blockbuster epik tentang umat manusia yang berusaha memindahkan planet Bumi keluar dari tata surya untuk menghindari matahari yang meledak.', 'https://youtu.be/23XQsJMYG84?si=j8lsKIO8eyB5sk23'),
            ('Creation of the Gods I', 'Epic, Fantasy, Action, Movie', 'Film fantasi mitologi Tiongkok yang super megah. Pertarungan antara manusia, dewa, dan siluman rubah yang sangat sinematik!', 'https://youtu.be/0ucTl-cxIjc?si=WXhTQZRzlCI0p03q'),
            ('Better Days', 'Youth, Drama, Crime, Movie', 'Film layar lebar yang sangat menyentuh dan bikin banjir air mata, membahas kerasnya persaingan ujian masuk universitas dan bullying.', 'https://youtu.be/8czah6JvHB4?si=BlWmAW6nHq6ixoyx')
        ]
        cursor.executemany('''INSERT INTO dracin_recommendations (judul, genre, sinopsis, video_url) VALUES (?, ?, ?, ?)''', contoh_dracin)
        
    conn.commit()
    conn.close()

def update_user_profile(user_id, username, profesi):
    conn = sqlite3.connect('rebahan_v4.db')
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM user_profiles WHERE user_id = ?", (user_id,))
    if cursor.fetchone():
        cursor.execute("UPDATE user_profiles SET last_career = ?, username = ? WHERE user_id = ?", (profesi, username, user_id))
    else:
        cursor.execute("INSERT INTO user_profiles (user_id, username, last_career) VALUES (?, ?, ?)", (user_id, username, profesi))
    conn.commit()
    conn.close()


# ==========================================
# FITUR: STATUS BOT BERGERAK (RICH PRESENCE)
# ==========================================
daftar_status = itertools.cycle([
    "Menemani kaum rebahan",
    "Nonton Veil of Shadows",
    "Mencari Jati Diri (!karir)",
    "Main 2048 (!main2048)",
    "Ngobrol Pintar (!chat)"
])

@tasks.loop(minutes=3)
async def ganti_status():
    await bot.change_presence(activity=discord.Game(next(daftar_status)))


# ==========================================
# FITUR: CUSTOM HELP & PROFIL DIGITAL
# ==========================================
@bot.command()
@commands.cooldown(1, 3, commands.BucketType.user)
async def help(ctx):
    embed = discord.Embed(title="Daftar Menu Bot Pendamping Rebahan", color=discord.Color.green())
    embed.add_field(name="!karir", value="Konsultasi jalur profesi masa depan.", inline=False)
    embed.add_field(name="!metime [genre]", value="Cari rekomendasi tontonan (bisa diisi genre tanpa kurung siku).", inline=False)
    embed.add_field(name="!main2048", value="Mainkan game asah otak 2048.", inline=False)
    embed.add_field(name="!topscore", value="Lihat papan peringkat 2048 di server ini.", inline=False)
    embed.add_field(name="!profil", value="Lihat ID Card dan statistik rebahanmu.", inline=False)
    embed.add_field(name="!chat [pesan]", value="Mengobrol secara dinamis dengan kecerdasan buatan AI.", inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def profil(ctx):
    user_id = ctx.author.id
    conn = sqlite3.connect('rebahan_v4.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT high_score FROM leaderboard WHERE user_id = ?", (user_id,))
    skor_row = cursor.fetchone()
    skor = skor_row[0] if skor_row else 0
    
    cursor.execute("SELECT last_career FROM user_profiles WHERE user_id = ?", (user_id,))
    karir_row = cursor.fetchone()
    karir = karir_row[0] if karir_row else "Belum pernah cek !karir"
    conn.close()
    
    if skor == 0: julukan = "Pemula Rebahan"
    elif skor < 500: julukan = "Penikmat Waktu Luang"
    elif skor < 1500: julukan = "Si Paling Healing"
    else: julukan = "Dewa 2048"

    embed = discord.Embed(title=f"ID Card: {ctx.author.display_name}", color=discord.Color.blurple())
    embed.set_thumbnail(url=ctx.author.display_avatar.url)
    embed.add_field(name="Gelar Kehormatan", value=julukan, inline=False)
    embed.add_field(name="Rekor 2048", value=f"{skor} Poin", inline=True)
    embed.add_field(name="Minat Karir", value=karir, inline=True)
    await ctx.send(embed=embed)


# ==========================================
# FITUR: INTERGRASI AI CHATBOT (GOOGLE GEMINI)
# ==========================================
@bot.command()
@commands.cooldown(1, 4, commands.BucketType.user)
async def chat(ctx, *, pesan: str):
    API_KEY = os.getenv("GEMINI_API_KEY")
    if not API_KEY:
        await ctx.send("Waduh, GEMINI_API_KEY belum diatur di file .env kamu!")
        return

    # Setel kunci API
    genai.configure(api_key=API_KEY)
    
    # Pakai model Gemini 2.5 Flash terbaru dari Google
    model = genai.GenerativeModel('gemini-2.5-flash')

    async with ctx.typing():
        try:
            # Format instruksi agar Gemini bertingkah seperti teman rebahan
            instruksi = f"Kamu adalah asisten chat bot pendamping kaum rebahan yang cerdas dan suportif. Jawablah menggunakan bahasa Indonesia yang santai, asyik, dan mudah dipahami. Pertanyaan user: {pesan}"
            
            # Meminta respons AI secara asinkron agar bot tidak macet
            response = await model.generate_content_async(instruksi)
            reply = response.text
            
            if not reply:
                reply = "Aku mendengarmu, tapi aku bingung harus merespons apa nih."
                
            embed = discord.Embed(description=reply, color=discord.Color.blue())
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("Waduh, koneksi ke Google Gemini lagi ngambek nih. Cek terminal ya!")
            print(f"[AI ERROR] {e}")


# ==========================================
# FITUR: SARAN KARIR (INTERAKTIF & RE-ROLL)
# ==========================================
class CareerNextButton(discord.ui.View):
    def __init__(self, kategori, current_profesi):
        super().__init__(timeout=120)
        self.kategori = kategori
        self.current_profesi = current_profesi

    @discord.ui.button(label="Gak Suka? Cari yang lain", style=discord.ButtonStyle.secondary)
    async def next_career(self, interaction: discord.Interaction, button: discord.ui.Button):
        conn = sqlite3.connect('rebahan_v4.db')
        cursor = conn.cursor()
        cursor.execute("SELECT profesi, deskripsi FROM career_data WHERE kategori = ? AND profesi != ? ORDER BY RANDOM() LIMIT 1", (self.kategori, self.current_profesi))
        hasil = cursor.fetchone()
        conn.close()

        if hasil:
            profesi, deskripsi = hasil
            update_user_profile(interaction.user.id, str(interaction.user), profesi)
            embed = discord.Embed(title=f"Alternatif Karir: {profesi}", description=deskripsi, color=discord.Color.purple())
            self.current_profesi = profesi 
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("Waduh, stok rekomendasi untuk kategori ini udah habis!", ephemeral=True)

class CareerMenu(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Teknologi", description="Sistem, otomatisasi, dan arsitektur software."),
            discord.SelectOption(label="Kreatif", description="Desain grafis, UI/UX, dan estetika visual."),
            discord.SelectOption(label="Data & AI", description="Analisis angka dan kecerdasan buatan."),
            discord.SelectOption(label="Komunitas & Platform", description="Fokus ke bot, server, dan interaksi user."),
            discord.SelectOption(label="Riset & Hardware", description="Pengembangan drone, hardware, dan IoT.")
        ]
        super().__init__(placeholder="Pilih bidang yang paling kamu minati...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        kategori = self.values[0]
        conn = sqlite3.connect('rebahan_v4.db')
        cursor = conn.cursor()
        cursor.execute("SELECT profesi, deskripsi FROM career_data WHERE kategori = ? ORDER BY RANDOM() LIMIT 1", (kategori,))
        hasil = cursor.fetchone()
        conn.close()

        if hasil:
            profesi, deskripsi = hasil
            update_user_profile(interaction.user.id, str(interaction.user), profesi)
            embed = discord.Embed(title=f"Rekomendasi: {profesi}", description=deskripsi, color=discord.Color.blue())
            view_next = CareerNextButton(kategori, profesi)
            await interaction.response.send_message(embed=embed, view=view_next, ephemeral=True)

class CareerView(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.add_item(CareerMenu())

@bot.command()
async def karir(ctx):
    embed = discord.Embed(
        title="Konsultasi Karir",
        description="Silakan pilih bidang yang paling menggambarkan dirimu di bawah ini!",
        color=discord.Color.dark_theme()
    )
    await ctx.send(embed=embed, view=CareerView())


# ==========================================
# FITUR: REKOMENDASI DRACIN (!metime)
# ==========================================
@bot.command()
@commands.cooldown(1, 5, commands.BucketType.user)
async def metime(ctx, *, genre_pilihan: str = None):
    conn = sqlite3.connect('rebahan_v4.db')
    cursor = conn.cursor()

    if genre_pilihan:
        kata_kunci = genre_pilihan.lower().split()
        query = "SELECT judul, genre, sinopsis, video_url FROM dracin_recommendations WHERE "
        kondisi = [f"LOWER(genre) LIKE ?" for _ in kata_kunci]
        query += " AND ".join(kondisi) 
        query += " ORDER BY RANDOM() LIMIT 1"
        parameter = [f"%{kata}%" for kata in kata_kunci]
        cursor.execute(query, parameter)
    else:
        cursor.execute("SELECT judul, genre, sinopsis, video_url FROM dracin_recommendations ORDER BY RANDOM() LIMIT 1")
    
    hasil = cursor.fetchone()
    conn.close()

    if hasil:
        judul, genre, sinopsis, video_url = hasil
        embed = discord.Embed(title=f"Tontonan: {judul}", description=f"**Genre:** {genre}\n\n**Sinopsis:**\n{sinopsis}", color=discord.Color.red())
        await ctx.send(embed=embed)
        await ctx.send(video_url)
    else:
        await ctx.send(f"Belum ada drama dengan kombinasi genre '{genre_pilihan}'. Coba genre: romance, horror, fantasy, mystery.")


# ==========================================
# FITUR: GAME 2048 & LEADERBOARD
# ==========================================
class Logika2048:
    def __init__(self):
        self.board = [[0]*4 for _ in range(4)]
        self.score = 0
        self.spawn_angka(); self.spawn_angka()

    def spawn_angka(self):
        kosong = [(r, c) for r in range(4) for c in range(4) if self.board[r][c] == 0]
        if kosong:
            r, c = random.choice(kosong)
            self.board[r][c] = 2 if random.random() < 0.9 else 4

    def geser_kiri(self):
        bergerak = False
        for r in range(4):
            baris = [x for x in self.board[r] if x != 0]
            baris_baru = []
            skip = False
            for i in range(len(baris)):
                if skip: skip = False; continue
                if i < len(baris) - 1 and baris[i] == baris[i+1]:
                    baris_baru.append(baris[i] * 2)
                    self.score += baris[i] * 2
                    skip = True; bergerak = True
                else: baris_baru.append(baris[i])
            baris_baru.extend([0] * (4 - len(baris_baru)))
            if self.board[r] != baris_baru: bergerak = True
            self.board[r] = baris_baru
        return bergerak

    def reverse(self):
        for r in range(4): self.board[r].reverse()
    def transpose(self):
        self.board = [list(x) for x in zip(*self.board)]

    def gerak(self, arah):
        bergerak = False
        if arah == 'kiri': bergerak = self.geser_kiri()
        elif arah == 'kanan': self.reverse(); bergerak = self.geser_kiri(); self.reverse()
        elif arah == 'atas': self.transpose(); bergerak = self.geser_kiri(); self.transpose()
        elif arah == 'bawah': self.transpose(); self.reverse(); bergerak = self.geser_kiri(); self.reverse(); self.transpose()
        if bergerak: self.spawn_angka()
        return bergerak

    def render_papan(self):
        teks = "```text\n\n"
        for baris in self.board:
            baris_rapi = ""
            for x in baris:
                if x == 0:
                    baris_rapi += "   ."
                else:
                    baris_rapi += str(x).rjust(4)
            teks += baris_rapi + "\n\n"
        teks += f"Skor Kamu: {self.score}\n```"
        return teks

class Tampilan2048(discord.ui.View):
    def __init__(self, user):
        super().__init__(timeout=300) 
        self.game = Logika2048()
        self.user = user 
    
    async def update_pesan(self, interaction):
        embed = discord.Embed(title="Mode Healing: Game 2048", description=self.game.render_papan(), color=discord.Color.gold())
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Atas", style=discord.ButtonStyle.primary, row=0)
    async def atas(self, interaction, button):
        if interaction.user == self.user: self.game.gerak('atas'); await self.update_pesan(interaction)

    @discord.ui.button(label="Kiri", style=discord.ButtonStyle.primary, row=1)
    async def kiri(self, interaction, button):
        if interaction.user == self.user: self.game.gerak('kiri'); await self.update_pesan(interaction)

    @discord.ui.button(label="Bawah", style=discord.ButtonStyle.primary, row=1)
    async def bawah(self, interaction, button):
        if interaction.user == self.user: self.game.gerak('bawah'); await self.update_pesan(interaction)

    @discord.ui.button(label="Kanan", style=discord.ButtonStyle.primary, row=1)
    async def kanan(self, interaction, button):
        if interaction.user == self.user: self.game.gerak('kanan'); await self.update_pesan(interaction)

    @discord.ui.button(label="Simpan Rekor Skor", style=discord.ButtonStyle.success, row=2)
    async def simpan_skor(self, interaction, button):
        if interaction.user != self.user:
            await interaction.response.send_message("Ini bukan sesi game kamu!", ephemeral=True); return
        
        user_id = interaction.user.id
        username = str(interaction.user)
        skor_sekarang = self.game.score
        
        conn = sqlite3.connect('rebahan_v4.db')
        cursor = conn.cursor()
        cursor.execute("SELECT high_score FROM leaderboard WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        
        if row is None:
            cursor.execute("INSERT INTO leaderboard (user_id, username, high_score) VALUES (?, ?, ?)", (user_id, username, skor_sekarang))
            pesan = f"Skor {skor_sekarang} berhasil disimpan sebagai rekor pertama kamu!"
        else:
            if skor_sekarang > row[0]:
                cursor.execute("UPDATE leaderboard SET username = ?, high_score = ? WHERE user_id = ?", (username, skor_sekarang, user_id))
                pesan = f"Hebat! Rekor barumu {skor_sekarang} berhasil disimpan (Lama: {row[0]})!"
            else:
                pesan = f"Skormu ({skor_sekarang}) belum melewati rekor tertinggimu ({row[0]})."
        
        conn.commit()
        conn.close()
        await interaction.response.send_message(pesan, ephemeral=True)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def main2048(ctx):
    view = Tampilan2048(ctx.author)
    embed = discord.Embed(title="Mode Healing: Game 2048", description=view.game.render_papan(), color=discord.Color.gold())
    await ctx.send(embed=embed, view=view)

@bot.command()
async def topscore(ctx):
    conn = sqlite3.connect('rebahan_v4.db')
    cursor = conn.cursor()
    cursor.execute("SELECT username, high_score FROM leaderboard ORDER BY high_score DESC LIMIT 5")
    rows = cursor.fetchall()
    conn.close()
    
    embed = discord.Embed(title="Papan Peringkat Game 2048", color=discord.Color.gold())
    if rows:
        embed.description = "".join([f"{i}. {row[0]} - {row[1]} Poin\n" for i, row in enumerate(rows, 1)])
    else:
        embed.description = "Belum ada rekor skor. Jadilah yang pertama!"
    await ctx.send(embed=embed)


# ==========================================
# PENANGANAN ERROR GLOBAL
# ==========================================
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"Sabar dulu... Tunggu {error.retry_after:.2f} detik lagi ya.")
    elif isinstance(error, commands.CommandNotFound):
        pass 
    else:
        print(f"[ERROR] {error}")

# ==========================================
# EVENT SAAT BOT NYALA
# ==========================================
@bot.event
async def on_ready():
    setup_database()
    ganti_status.start() 
    print(f'[OK] Login berhasil sebagai {bot.user}')
    print('[INFO] Bot siap beroperasi menggunakan Google Gemini 2.5 Flash!')

# ==========================================
# JALANKAN BOT
# ==========================================
TOKEN = os.getenv("DISCORD_TOKEN")
if TOKEN: bot.run(TOKEN)
else: print("[ERROR] Token tidak ditemukan!")