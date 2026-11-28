# DEZZ NOKOS GACHA BOT (Demo)

Telegram gacha bot untuk hadiah demo/fiktif. Nomor yang ditampilkan tidak aktif dan tidak dapat menerima OTP.

## Deploy lewat GitHub + Railway
1. Buat bot di Telegram melalui `@BotFather`, salin token. Jangan bagikan token.
2. Buat repository GitHub baru, upload semua file project ini.
3. Railway → New Project → Deploy from GitHub Repo → pilih repository.
4. Railway → service → Variables, tambahkan:
   - `BOT_TOKEN` = token dari BotFather
   - `ADMIN_ID` = Telegram numeric user ID admin
   - `DATABASE_PATH` = `/data/dezz.db`
5. Untuk menyimpan database, tambahkan Railway Volume dan mount path `/data`.
6. Deploy/redeploy. Buka bot Telegram lalu kirim `/start`.

## Perintah
- `/start` menu
- `/gacha` gacha 2 poin
- `/balance` cek poin
- `/stock` cek hadiah
- `/admin` petunjuk admin
- `/addstock Nama hadiah|jumlah|bobot`
- `/addpoints user_id jumlah`

Setiap user baru mendapat 10 poin demo. Admin ID harus berupa angka Telegram user ID. Jangan masukkan token ke source code atau GitHub.
