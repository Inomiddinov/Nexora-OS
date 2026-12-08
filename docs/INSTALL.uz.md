# NEXORA OS tizimini sinash va o‘rnatish

**Joriy holat.** Avval PROJECT_STATUS.md faylini o‘qing. Ushbu ishlab chiqish versiyasi noutbukda hali tasdiqlanmagan. Birinchi sinovni BUILD.md qo‘llanmasidagi QEMU virtual mashinasida o‘tkazing. Muhim fayllar va BitLocker tiklash kalitining nusxasini boshqa joyda saqlang.

## USB orqali sinash

Yig‘ilgan ISO faylining SHA-256 qiymatini SHA256SUMS faylidagi qiymat bilan to‘liq solishtiring. Windows PowerShell uchun buyruq:

```powershell
Get-FileHash -Algorithm SHA256 .\nexora-os-x86_64.iso
```

Virtual sinovlardan keyin bo‘sh USB fleshkani tanlang. Rufus dasturida ISO fayli hamda fleshkaning hajmini tekshiring, taklif qilinsa DD rejimini tanlang. Balena Etcher dasturida fayl va USB qurilmani tanlab, yozish hamda tekshirish tugashini kuting. Yozish fleshkadagi ma’lumotlarni o‘chiradi. Ventoy avvaldan o‘rnatilgan bo‘lsa, ISO faylini uning ma’lumotlar bo‘limiga nusxalash mumkin. Ushbu tasvirning Rufus, Etcher va Ventoy bilan mosligi hali amalda tekshirilmagan.

Bu versiya UEFI rejimiga mo‘ljallangan. Secure Boot imzolari yo‘q. Windows qurilmasida UEFI sozlamalarini o‘zgartirishdan oldin BitLocker tiklash kaliti yoningizda bo‘lsin. Bir martalik yuklash menyusida USB qurilmani, so‘ng **Try NEXORA OS** bandini tanlang. Sensorli ekran, Wi-Fi, ovoz, aylantirish va uyqu rejimini sinang.

## O‘rnatish

1. Welcome oynasida **Install NEXORA OS** tugmasini bosing. Tizim tilini, vaqt mintaqasini va klaviatura tartibini tanlang. Internetga ulanmasdan ham o‘rnatish ko‘zda tutilgan.
2. Disk modeli, hajmi va qurilma yo‘lini tekshiring. **Erase entire disk** diskdagi barcha bo‘lim va fayllarni o‘chiradi. **Use unallocated GPT space** faqat ajratilmagan bo‘sh joyda yangi 1 GiB EFI bo‘limi va tizim bo‘limini yaratadi. Kamida 25 GiB bo‘sh joy tanlang. Btrfs yoki ext4 fayl tizimi mavjud. Shifrlash uchun LUKS bandini belgilang va alohida parol kiriting.
3. Windows bilan bitta diskdan foydalansangiz, faqat avvaldan ajratilmagan GPT joyini tanlang. Mavjud Windows yoki tiklash bo‘limi yonida **Erase** yozuvini ko‘rsangiz, to‘xtang. O‘rnatuvchi mavjud bo‘limni kichraytirmaydi. Ikki tizimli yuklash hali virtual diskda to‘liq sinovdan o‘tmagan.
4. Yangi foydalanuvchi nomi va parolni kiriting. Barcha amallarni birma-bir tekshiring. Mos kelgan taqdirdagina ekranda ko‘rsatilgan tasdiqlash matnini yozib, o‘rnatishni boshlang. Shu bosqichgacha bekor qilish mumkin.
5. O‘rnatish tugagani haqida xabar chiqquncha kuting. Qayta yuklashda USB qurilmani chiqarib oling. Yangi hisobga kiring. Internetga ulangach, Update Manager orqali tizimni to‘liq yangilang.

Grafik muhit ochilmasa, GRUB menyusidan **NEXORA recovery console** bandini tanlang yoki Ctrl+Alt+F2 bosing. Vaqtinchalik foydalanuvchi konsolida `startx /usr/bin/nexora-install -- :1` buyrug‘i bilan grafik o‘rnatuvchini ishga tushirib ko‘ring. Xato yuz bersa, qaytadan urinishdan oldin disk bo‘limlari holatini tekshiring.
