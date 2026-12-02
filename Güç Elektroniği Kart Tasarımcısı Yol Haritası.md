# Güç Elektroniği Kart Tasarımcısı Yol Haritası

Dec 2, 2026 · @Tamer

Haftada 10–15 saat çalışmayla 6 aşamalık bu yol haritası 18–24 ay sürer. Ana odak DC-DC dönüştürücüler ve motor sürücüleri, diğer konular son aşamada. Her aşama gerçek bir kartla biter: bu alanda kart tasarlayıp çalıştırmadan, bozup tamir etmeden gerçek ilerleme olmuyor.

## Aşama 0: Temeller (1–3 ay, eksiklerinize göre)

**Teori**

- Kompleks sayılar, Laplace dönüşümü, transfer fonksiyonu, Bode diyagramı. Kontrol döngüsü tasarımının tamamı bunun üzerine kurulu.
- Devre teorisi: RLC geçici rejim, empedans, rezonans.
- Yarı iletkenler: diyot, MOSFET ve BJT davranışı. Datasheet okumayı öğrenin (Qg, Coss, Rds(on)'un sıcaklıkla değişimi, SOA eğrisi).
- Op-amp temelleri: fark yükselteci, filtreler, offset ve bant genişliği.

**Pratik**

- Osiloskop kullanımı. Prob topraklama tuzağına dikkat edin: uzun toprak kablosu switch node ölçümünü tamamen bozar. Yaylı toprak ucu kullanın.
- Laboratuvar güç kaynağında akım sınırlama, multimetre ve havya/SMD lehim becerisi.

## Aşama 1: Güç elektroniği temelleri (2–3 ay)

- **Anahtarlamalı dönüştürücü mantığı:** volt-saniye ve amper-saniye dengesi, kararlı durum analizi.
- **Temel topolojiler:** buck, boost, buck-boost. CCM/DCM ayrımı, ripple hesapları.
- **Bileşen seçimi:**
  - *MOSFET:* iletim ve anahtarlama kayıpları, gate şarjı, body diyot ve ters toparlanma.
  - *Kondansatör:* ESR, ripple akımı, MLCC'lerde DC bias ile kapasite kaybı (çok sık yapılan bir hata).
  - *İndüktör:* doyma akımı, çekirdek ve bakır kayıpları, malzeme farkları (ferrit, toz demir).
- **Termal hesap:** θJA ve θJC, bakır alanıyla soğutma, soğutucu seçimi.
- **Simülasyon:** LTspice ile başlayın (ücretsiz ve çok yaygın). Her topolojiyi önce simülasyonda kurun.

## Aşama 2: PCB tasarım temelleri (2 ay)

- **Araç:** KiCad (ücretsiz, profesyonel seviyede) ya da sektörde yaygın olan Altium. Önce KiCad'de akıcı olun, araç değiştirmek sonra kolaydır.
- **İş akışı:** şematik → footprint/kütüphane yönetimi → yerleşim → yönlendirme → DRC → Gerber/BOM/pick-and-place → üretim.
- **Standartlar:**
  - IPC-2152: iz genişliği ve akım taşıma.
  - IPC-2221 ve IEC 62368-1 / IEC 60664: yüksek gerilimde creepage ve clearance (yüzey ve hava mesafesi).
  - DFM/DFA kuralları: üretici kapasitesi, via boyutları, solder mask.
- **Katman yığını (stackup):** 2 ve 4 katman farkı. Güç kartları için tipik 4 katman: Sinyal / GND / Güç / Sinyal.

**Proje 1:** LDO + hazır modül/entegre ile basit bir buck (örneğin 12 V → 5 V, 2 A). Amaç üretime gönderip çalıştırabilmek. Mükemmel olması gerekmiyor.

- [ ] Proje 1 tamamlandı

## Aşama 3: Güç kartı layout uzmanlığı (2–3 ay)

Bu, sizi sıradan bir PCB tasarımcısından ayıracak aşama.

- **Sıcak döngü (hot loop):** yüksek di/dt taşıyan döngüyü tanımlayın ve alanını en aza indirin. Buck'ta bu döngü giriş kondansatörü, üst FET ve alt FET'ten oluşur. Giriş MLCC'si FET'lerin hemen yanında olmalı.
- **Switch node:** yüksek dv/dt üretir. Alanı küçük tutun ve hassas izlerden uzak tutun.
- **Gate sürüş döngüsü:** sürücü FET'e yakın olmalı, gate ve dönüş yolu birlikte gitmeli. Kelvin source bağlantısı kullanın.
- **Topraklama:** kesintisiz GND düzlemi, dönüş akımının nereden aktığını düşünmek. Güç toprağı ile sinyal toprağını tek noktada ve doğru yerde birleştirin.
- **Akım ölçümü:** shunt direnç üzerinden Kelvin (4 telli) bağlantı, fark yükseltecini yakına koymak.
- **Termal tasarım:** termal via dizileri, bakır kalınlığı (1 oz ve 2 oz), alanı katmanlara yaymak.
- **EMI temelleri:** diferansiyel ve ortak mod gürültü, giriş filtresi tasarımı, RC/RCD snubber, ringing analizi.

**İzlenecekler:** Rick Hartley'nin topraklama ve PCB konuşmaları (YouTube), Eric Bogatin'in sinyal ve güç bütünlüğü anlatımları, Phil's Lab ve Robert Feranec kanalları.

- [ ] **Proje 2:** Ayrık bileşenlerle senkron buck (kontrolcü entegre + harici FET'ler, 12 V → 5 V, 5–10 A). İki farklı layout yapıp switch node ringing'ini ve verimi karşılaştırın. Bu deney çok şey öğretir.

## Aşama 4: DC-DC derinleşme (4–6 ay) — ana alan

**Kontrol teorisi**

- Küçük sinyal modelleme (ortalama anahtar modeli).
- Gerilim modu ve akım modu kontrol (tepe ve ortalama), alt harmonik salınım ve eğim kompanzasyonu.
- Type II ve Type III kompanzatör tasarımı, faz ve kazanç payı.
- Döngü ölçümü: enjeksiyon direnci ile Bode ölçümü (Bode 100 gibi bir cihaz ya da daha uygun alternatifler).

**İzole topolojiler**

- Flyback (en yaygın), forward, push-pull, yarım ve tam köprü.
- Rezonans dönüştürücüler: LLC, faz kaydırmalı tam köprü (PSFB).
- Senkron doğrultma.

**Manyetik tasarım**

- Transformatör ve indüktör tasarımı: çekirdek seçimi, sarım, kaçak endüktans, hava aralığı.
- Yakınlık ve deri etkisi, litz tel, planar manyetikler.

**Dijital kontrol (isteğe bağlı ama değerli)**

- TI C2000, Microchip dsPIC, STM32G4 gibi güç odaklı MCU'lar. Dijital PWM ve ADC senkronizasyonu.

**Simülasyon:** LTspice'a ek olarak SIMetrix/SIMPLIS (kontrol döngüsü analizi için çok iyi) ve PLECS.

- [ ] **Proje 3:** İzole flyback (24 V → 12 V, \~30 W). Trafoyu kendiniz tasarlayıp sarın.
- [ ] **Proje 4:** Kompanzasyonunu kendiniz hesapladığınız bir dönüştürücü. Döngüyü ölçün ve teoriyle karşılaştırın.
- [ ] **İleri seviye:** LLC dönüştürücü (\~200 W).

## Aşama 5: Motor sürücüleri (4–6 ay) — ana alan

**Motorlar**

- Fırçalı DC, BLDC, PMSM, step motor, asenkron motor (ACIM).
- Motor parametreleri: Kt, Ke, faz direnci ve endüktansı, kutup çifti.

**Güç katmanı**

- H-köprü ve 3 fazlı inverter.
- Gate sürücüler: bootstrap devresi ve sınırları, izole sürücüler, dead-time.
- DC bara kondansatörü: ripple akımı hesabı, elektrolitik ve film kondansatör.
- Rejeneratif enerji, fren chopper, ters akım koruması.

**Ölçüm ve geri besleme**

- Akım ölçümü: alt taraf tek shunt, üç shunt, faz içi (inline) shunt ve Hall sensör. Her birinin layout gereksinimleri farklıdır.
- Konum: Hall sensörleri, enkoder, resolver.

**Kontrol**

- 6 adımlı (trapez) komütasyon → FOC (Clarke/Park dönüşümleri, PI akım döngüleri) → sensörsüz kontrol (back-EMF, gözlemciler).
- PWM teknikleri: sinüs PWM, SVPWM.

**Koruma**

- Aşırı akım, desatürasyon algılama, UVLO, aşırı sıcaklık, kısa devre yanıt süresi.

**Motor sürücü layout özel konuları**

- Fazlar arasında simetri.
- Yüksek akım yolları: kalın bakır, gerekirse bus bar.
- Gate sürücü ile FET arasında kısa mesafe.
- Shunt'tan ADC'ye kadar temiz analog yol.
- Güç ve kontrol bölgelerinin ayrılması.

* [ ] **Proje 5:** Fırçalı DC motor için H-köprü, akım ölçümlü (12–24 V).
* [ ] **Proje 6:** 3 fazlı BLDC/PMSM sürücü (24 V, 10–20 A). Önce 6 adım, sonra FOC. Bu kart portföyünüzün yıldızı olur.
* [ ] **İleri seviye:** 48 V ve daha yüksek güç, sensörsüz FOC.

## Aşama 6: Diğer konular (sürekli, ilgiye göre)

| Konu | Neden önemli |
| --- | --- |
| PFC (Güç Faktörü Düzeltme) | Şebekeden beslenen her güç kaynağının ön katı. Boost PFC'den totem-pole PFC'ye ilerleyin. |
| İnvertörler (DC-AC) | Güneş ve UPS uygulamaları. Şebeke senkronizasyonu (PLL), LCL filtre. |
| Wide bandgap: GaN ve SiC | Yüksek frekans ve verim. Layout hassasiyeti çok daha yüksek, sektör buraya gidiyor. |
| Gate sürücü tasarımı | İzolasyon, CMTI, negatif kapama gerilimi (SiC için). |
| LED sürücüler | Sabit akım kontrolü, dimming. |
| Güneş MPPT dönüştürücüler | DC-DC bilginizin doğrudan uygulaması. |
| EMC testleri ve standartları | CISPR 11/32/25 (iletilen ve yayılan emisyon), IEC 61000-4-x bağışıklık testleri, LISN ile ön uyumluluk ölçümü. |
| Güvenilirlik | Derating, kondansatör ömür hesabı, termal döngü, MTBF. |
| Yüksek gerilim güvenliği | İzolasyon sınıfları, izolasyon trafosu ile çalışma, diferansiyel prob kullanımı. |
| Termal simülasyon | Kart ve soğutucu analizi. |

## Önerilen kaynaklar

**Temel kitaplar**

- Erickson & Maksimović, *Fundamentals of Power Electronics*. Alanın kutsal kitabı, özellikle kontrol bölümleri.
- Mohan, Undeland, Robbins, *Power Electronics*.
- Christophe Basso, *Switch-Mode Power Supplies: SPICE Simulations and Practical Designs*.
- Sanjaya Maniktala, *Switching Power Supplies A–Z*. Çok pratik.
- Pressman, *Switching Power Supply Design*.

**Manyetik**

- McLyman, *Transformer and Inductor Design Handbook*.
- Würth Elektronik'in manyetik ve EMC üzerine ücretsiz kaynakları.

**EMC ve PCB**

- Henry Ott, *Electromagnetic Compatibility Engineering*.
- Eric Bogatin, *Signal and Power Integrity – Simplified*.

**Motor sürücüleri**

- Austin Hughes, *Electric Motors and Drives*. Giriş için iyi.
- R. Krishnan, *Electric Motor Drives*. İleri seviye.

**Online**

- CU Boulder'ın Coursera'daki Power Electronics serisi (Erickson'un dersleri).
- Ridley Engineering makaleleri (kontrol ve manyetik).
- TI, Infineon, ST ve ADI uygulama notları ile referans tasarımları. Bunlar altın değerinde: her referans kartın layout'unu inceleyin.

## Sürekli edinilecek alışkanlıklar

1. **Kart açma (bring-up) prosedürü:** akım sınırlı kaynakla, kademeli gerilimle ve önce kontrol katı olmak üzere adım adım. Termal kamera bulabilirseniz çok işe yarar.
2. **Arıza analizi:** yanan her FET bir derstir. Nedenini bulmadan yenisini takmayın.
3. **Tasarım notu tutun:** her proje için hesaplar, simülasyon ve ölçüm karşılaştırması, hatalar.
4. **Referans tasarım okuyun:** iyi bir kartın layout'unu inceleyip "bu bileşeni neden buraya koymuşlar?" diye sorun.
5. **Portföy:** projelerinizi GitHub'da şematik, layout, ölçüm sonuçları ve dalga şekilleriyle yayınlayın. İş başvurularında çok etkili olur.

**Özet sıra:** Temeller → güç elektroniği temelleri → PCB temelleri → güç layout'u → DC-DC (kontrol + izole + manyetik) → motor sürücüleri → PFC/WBG/EMC ve diğerleri.
