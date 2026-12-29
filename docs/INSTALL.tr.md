# NEXORA OS'u deneme ve kurma

[English](INSTALL.en.md)

**Güncel durum.** Bir kalıbı kullanmadan önce [PROJECT_STATUS.md](../PROJECT_STATUS.md) dosyasını okuyun. Geliştirme sürümünün dizüstü bilgisayarlarda kullanım için onaylanmış bir derlemesi yoktur. Önce [BUILD.md](BUILD.md) dosyasındaki geçici QEMU ortamında deneme adımlarını uygulayın. Yedeklerinizi ve varsa BitLocker kurtarma anahtarınızı bilgisayardan ayrı bir yerde saklayın.

## Kurulum yapmadan deneme

Kendi derlediğiniz aday sürümün yayın dizininde `sha256sum -c SHA256SUMS` komutunu çalıştırın. Windows'ta `Get-FileHash -Algorithm SHA256 .\nexora-os-x86_64.iso` komutunu çalıştırın ve çıkan 64 onaltılık karakterin tamamını ISO kaydıyla karşılaştırın. Sağlama toplamını güvenilir bir kaynaktan edinin.

Sanal makine testleri başarıyla tamamlandıktan sonra içeriğini kaybetmeyi göze alabileceğiniz yedek bir USB bellek hazırlayın. Rufus'ta bu belleği ve ISO dosyasını seçin. Sunulursa DD kalıp modunu seçin, hedefi kontrol edin ve onaylayın. Balena Etcher'da **Flash from file** seçeneğini kullanın, yedek belleği seçin, kapasitesini doğrulayın, yazdırın ve doğrulamanın bitmesini bekleyin. Bu doğrudan yazma yöntemleri henüz bu kalıpla denenmedi. Zaten Ventoy kullanıyorsanız ISO dosyasını Ventoy'un veri bölümüne kopyalayın ve açılış menüsünden seçin. Ventoy'un kendisini kurmak USB belleği yeniden bölümlendirir. NEXORA'nın GRUB loopback girdisi ve Ventoy uyumluluğu henüz uçtan uca sınanmadı.

Önyükleme zinciri imzasızdır. Bu aday sürüm için UEFI kullanın ve Secure Boot'u kapalı tutun. Windows yüklü bir dizüstü bilgisayarda aygıt yazılımı ayarlarını değiştirmek BitLocker kurtarma ekranını açabilir. Tek seferlik önyükleme menüsünden USB belleği, ardından **Try NEXORA OS** seçeneğini seçin. Kuruluma karar vermeden önce Wi-Fi, ses, dokunmatik ekran, ekran döndürme, ekran klavyesi, uykuya alma ve uyandırma işlevlerini deneyin.

## Kurulum

1. Uygulama başlatıcısından **NEXORA Install NEXORA OS** veya Welcome ekranından **Install NEXORA OS** seçeneğini açın. Kurulacak sistemin dilini, saat dilimini ve klavye düzenini seçin. Kurulum için Wi-Fi bağlantısı isteğe bağlıdır.
2. Modeli, kapasiteyi ve aygıt yolunu kontrol ederek diski seçin. **Erase entire disk** bölüm tablosunu değiştirir ve diskteki tüm bölümleri siler. **Use unallocated GPT space** seçilen boş alanda ayrı bir 1 GiB EFI bölümü ve bir kök bölüm oluşturur. Alanı elle belirlemek için başlangıç konumunu MiB cinsinden ve boyutu ayarlayın. En az 25 GiB ayırın. Kök bölüm için varsayılan dosya sistemi Btrfs'tir. ext4 seçebilir veya LUKS'u etkinleştirip ayrı bir disk parolası girebilirsiniz.
3. Diski Windows ile paylaşacaksanız yalnızca mevcut ayrılmamış GPT alanını kullanın. İnceleme ekranı EFI ve Windows uyumlu bölümleri gösterir. Salt okunur denetimler FAT bölümlerinde Windows Boot Manager'ı, okunabilir NTFS bölümlerinde ise Windows kayıt defteri kovanını arar. Şifreli birimlerde yalnızca bölüm türü görünebilir. Kurulum programı yeni bir ESP oluşturur ve Windows ESP'sine dokunmaz. Mevcut dosya sistemlerini küçültemez. Çift önyüklemede verilerin korunduğu henüz geçici bir diskte doğrulanmadı. **Silinecekler arasında herhangi bir Windows veya kurtarma bölümü varsa durun.**
4. Yeni hesabınızın kullanıcı adını ve parolasını girin. Planlanan işlemlerin **her birini** gözden geçirin. Yalnızca model ve işlemler amacınıza uygunsa ekranda gösterilen aygıt onay metnini yazın ve **Install NEXORA OS** seçeneğini seçin. Hedefte değişiklik yapılmaması için bu adımdan önce pencereyi kapatın veya işlemi iptal edin.
5. Bölümlendirme ve paket kurulumu sırasında bilgisayarı açık tutun. Yalnızca tamamlanma iletisi göründükten sonra yeniden başlatın. Yeniden başlatırken USB belleği çıkarın. Yeni kullanıcı hesabınızla oturum açın. İnternete bağlandıktan sonra tam sistem yükseltmesi için Update Manager'ı açın.

Masaüstü açılmazsa GRUB'da **NEXORA recovery console** seçeneğini seçin veya Ctrl+Alt+F2 tuşlarına basın. Canlı oturum konsolu kısıtlı kullanıcıyla oturum açar. X11 üzerinden kurulum oturumunu başlatmak için burada `startx /usr/bin/nexora-install -- :1` komutunu çalıştırın. Grafik arayüz hâlâ açılmıyorsa diske yazmadan durun. Kurulum yarıda kaldıysa USB bellekten yeniden başlatıp canlı oturumda bölüm tablosunu tekrar inceleyin. İptal etmek veya yeniden başlatmak silinen verileri geri getirmez.
