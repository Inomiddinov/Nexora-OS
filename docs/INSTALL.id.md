# Coba dan pasang NEXORA OS

[English version](INSTALL.en.md)

**Status saat ini.** Periksa PROJECT_STATUS.md sebelum menggunakan image apa pun. Source pengembangannya belum memiliki build laptop yang tersertifikasi. Mulailah dengan prosedur QEMU sekali pakai di BUILD.md. Simpan cadangan dan kunci pemulihan BitLocker terpisah dari komputer.

## Coba sesi live

Untuk kandidat yang Anda build sendiri, jalankan `sha256sum -c SHA256SUMS` di direktori rilisnya. Di Windows, jalankan `Get-FileHash -Algorithm SHA256 .\nexora-os-x86_64.iso` dan bandingkan seluruh 64 karakter heksadesimalnya dengan entri ISO. Gunakan checksum yang diperoleh dari sumber tepercaya.

Setelah diterima di VM, siapkan USB flash drive cadangan yang isinya boleh hilang. Rufus: pilih flash drive dan ISO tersebut, pilih mode DD image jika ditawarkan, periksa targetnya, lalu konfirmasi. Balena Etcher: pilih Flash from file, pilih flash drive cadangan, verifikasi kapasitasnya, flash, lalu tunggu verifikasinya. Jalur raw-write ini masih menunggu pengujian dengan image ini. Jika Anda sudah menggunakan Ventoy, salin ISO ke volume datanya dan pilih dari menu boot-nya. Memasang Ventoy itu sendiri akan mempartisi ulang USB flash drive. Entri loopback GRUB NEXORA dan kompatibilitas Ventoy masih perlu pengujian end-to-end.

Rantai boot-nya tidak bertanda tangan (unsigned). Gunakan UEFI dengan Secure Boot mati untuk kandidat ini. Mengubah pengaturan firmware di laptop Windows dapat memicu pemulihan BitLocker. Gunakan menu boot sekali pakai untuk USB. Pilih **Try NEXORA OS**. Coba Wi-Fi, audio, sentuh, rotasi, keyboard di layar, suspend, dan resume sebelum mempertimbangkan instalasi.

## Instalasi

1. Buka **NEXORA Install NEXORA OS** dari launcher atau **Install NEXORA OS** dari Welcome. Pilih bahasa terpasang, zona waktu, dan keyboard. Wi-Fi bersifat opsional untuk instalasi.
2. Pilih disk berdasarkan model, kapasitas, dan path perangkatnya. **Erase entire disk** mengganti tabel partisinya dan menghancurkan semua partisinya. **Use unallocated GPT space** membuat partisi EFI 1 GiB terpisah dan partisi root di dalam wilayah bebas yang dipilih. Sesuaikan MiB awal dan ukurannya untuk extent manual. Sediakan setidaknya 25 GiB. Root secara bawaan menggunakan Btrfs. Anda dapat memilih ext4 atau mengaktifkan LUKS dan memasukkan passphrase disk terpisah.
3. Untuk disk yang dipakai bersama Windows, gunakan hanya wilayah GPT tak teralokasi yang sudah ada. Tinjauan (review) mengidentifikasi partisi EFI dan partisi yang kompatibel dengan Windows. Probe read-only mencari Windows Boot Manager di FAT dan hive registry Windows di NTFS yang dapat dibaca. Volume terenkripsi mungkin hanya menampilkan tipe partisinya. Installer membuat ESP baru dan membiarkan ESP Windows tetap di tempatnya. Installer tidak dapat mengecilkan filesystem yang sudah ada. Pelestarian dual-boot masih menunggu pengujian di disk sekali pakai. Berhenti jika ada partisi Windows atau partisi pemulihan yang tercantum untuk dihapus.
4. Masukkan username dan password untuk akun baru Anda. Tinjau **setiap** operasi yang direncanakan. Ketik konfirmasi perangkat yang ditampilkan dan pilih **Install NEXORA OS** hanya jika model dan operasinya sesuai dengan maksud Anda. Tutup atau batalkan sebelum titik ini untuk membiarkan target tidak tersentuh.
5. Biarkan mesin tetap menyala selama pemartisian dan instalasi paket. Restart hanya setelah pesan selesai muncul. Cabut USB saat restart. Masuk sebagai pengguna baru Anda. Buka Update Manager untuk melakukan upgrade sistem penuh setelah terhubung ke internet.

Jika desktop tidak mau mulai, pilih **NEXORA recovery console** di GRUB, atau tekan Ctrl+Alt+F2. Konsol live masuk sebagai pengguna live yang terbatas. Jalankan `startx /usr/bin/nexora-install -- :1` di sana untuk sesi installer X11. Jika grafis tetap gagal, berhenti sebelum menulis ke disk. Setelah instalasi yang terputus, periksa tabel partisi lagi dari sesi live yang baru di-boot. Data yang terhapus tidak dipulihkan dengan membatalkan atau reboot.
