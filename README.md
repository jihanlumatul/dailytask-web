<p align="center">✨ DailyTask — To-Do List Web Application </p>

<p align="center">
  Aplikasi pengelola tugas sederhana untuk membantu mengatur aktivitas sehari-hari.
</p>

<br>
<p font-size: 22px > 📌 Tentang Proyek </p>

DailyTask adalah aplikasi To-Do List berbasis web yang dikembangkan menggunakan Python dan Flask. Aplikasi ini dibuat untuk membantu pengguna mencatat, mengelola, dan memantau daftar tugas sehari-hari.

Melalui DailyTask, pengguna dapat menambahkan tugas, mengubah informasi tugas, menentukan deadline, serta memantau status penyelesaian tugas.

<br>
<p font-size: 22px > 🚀 Fitur Utama </p>
Tambah Tugas — Menambahkan tugas baru ke dalam daftar. <br>
Edit Tugas — Mengubah judul dan informasi tugas. <br>
Hapus Tugas — Menghapus tugas yang tidak diperlukan. <br>
Status Tugas — Menandai tugas yang sudah selesai atau belum selesai. <br>
Deadline — Menentukan batas waktu penyelesaian tugas. <br>
Pengingat Deadline — Menampilkan peringatan ketika deadline terlewat. <br>
Dashboard Statistik — Menampilkan ringkasan jumlah tugas dan deadline. <br>
REST API — Mengelola data tugas melalui pertukaran data JSON. <br> <br>

<br>
<p font-size: 22px > ⚙️ Instalasi dan Menjalankan Aplikasi </p>

1. Clone Repository <br>
    git clone URL_REPOSITORY_KAMU

2. Masuk ke Folder Proyek <br>
    cd DailyTask-web

3. Buat Virtual Environment <br>
    python -m venv .venv

4. Aktifkan Virtual Environment.
Windows PowerShell: <br>
    .venv\Scripts\Activate.ps1

5. Instal Dependencies <br>
    pip install -r requirements.txt

6. Jalankan Aplikasi <br>
    python app.py

Buka browser dan akses: <br>
    http://127.0.0.1:5000

<br>
<p font-size: 22px > 🗄️ Database </p>
DailyTask menggunakan SQLite untuk menyimpan data tugas. <br>
Data tugas mencakup informasi: <br>
    ID tugas <br>
    Judul tugas <br>
    Status penyelesaian <br>
    Deadline tugas <br>

<br>
<p font-size: 22px > 🧑‍💻 Pengembang </p>
Nama    : Lumatul Jihan <br>
NPM     : 2371020134 <br>
Kelas   : 6D <br>
Proyek  : DailyTask - to do list (tugas komprehensif) <br>

<br>
<p font-size: 22px > 📌 Repository </p>

[https://github.com/jihanlumatul/dailytask-web.git]


<br>
<p align="center">
  DailyTask — Make Every Day More Organized. ✨
</p>

<br>

## Menjalankan Aplikasi Menggunakan Docker

Aplikasi DailyTask dapat dijalankan menggunakan Docker sehingga pengguna tidak perlu melakukan instalasi dependency secara manual.

### Persyaratan
- Docker Desktop
- Windows 10/11 atau sistem operasi yang mendukung Docker

### Langkah Menjalankan

1. Clone repository: <br>
   git clone URL_REPOSITORY
   

2. Masuk ke direktori proyek: <br>
   cd DailyTask-web

3. Build Docker image: <br>
   docker build -t dailytask .

4. Jalankan container: <br>
   docker run -d -p 5000:5000 --name dailytask-container -v "${PWD}/dailytask.db:/app/dailytask.db" dailytask

5. Buka aplikasi melalui browser: <br>
   http://localhost:5000

<br>
### Mengelola Container
<br>
Melihat container yang berjalan: <br>

```bash
docker ps
```
<br>
Menghentikan container: <br>

```bash
docker stop dailytask-container
```
<br>
Menjalankan kembali container:<br>

```bash
docker start dailytask-container
```
<br>
Melihat log aplikasi:<br>

```bash
docker logs dailytask-container
```
<br>
### Penyimpanan Data

Database menggunakan Docker Bind Mount sehingga file `dailytask.db` tetap tersimpan di komputer host meskipun container dihentikan atau dihapus.