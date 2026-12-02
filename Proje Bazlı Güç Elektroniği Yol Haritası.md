# Proje Bazlı Güç Elektroniği Yol Haritası

Dec 2, 2026 · @Tamer

14 proje, yarı zamanlı çalışmayla yaklaşık 24–30 ay. Teori, her projenin ihtiyaç duyduğu anda ve o kadar öğrenilir. Ağırlık DC-DC dönüştürücüler ve motor sürücülerinde. Her proje bir öncekinin ürettiği bilgi ve araçları kullanır: P1'de yapılan elektronik yük bütün DC-DC testlerinde, P5'te yapılan kontrol kartı motor projelerinde kullanılır.

## Proje sırası

Süreler PCB üretim ve kargo beklemesi dahil, yarı zamanlı çalışmaya göre tahmindir. Motor sürücüleri daha acilse Faz 4'ü Faz 3'ten önce yapabilirsiniz, yalnız P5 her ikisinin ön koşuludur.

1. **P1 — Elektronik yük** (4–6 hafta): KiCad akışı, op-amp, MOSFET SOA, termal
2. **P2 — Entegre buck kartı** (3–4 hafta): datasheet okuma, hot loop, verim ölçümü
3. **P3 — Ayrık senkron buck** (6–8 hafta): kayıp hesabı, gate sürüş, ringing ve snubber
4. **P4 — Boost ve döngü kompanzasyonu** (5–6 hafta): küçük sinyal model, Bode ölçümü
5. **P5 — Dijital kontrollü buck + kontrol kartı** (6–8 hafta): MCU, ADC-PWM senkronu, dijital kompanzatör
6. **P6 — Düşük gerilim flyback** (5–6 hafta): trafo tasarımı ve sarımı, opto geri besleme
7. **P7 — Şebeke beslemeli flyback** (6–8 hafta): izolasyon, EMI filtresi, ön uyumluluk ölçümü
8. **P8 — LLC rezonans dönüştürücü** (6–8 hafta): rezonans tank, ZVS, senkron doğrultma
9. **P9 — Fırçalı DC motor sürücü** (5–6 hafta): motor modeli, kaskad akım/hız kontrolü
10. **P10 — 3 fazlı BLDC sürücü** (8–10 hafta): 3 faz inverter layout, 6 adımlı komütasyon, koruma
11. **P11 — FOC yazılımı** (6–8 hafta): Clarke/Park, SVPWM, sensörsüz kontrol
12. **P12 — 48 V yüksek güç inverter** (10–12 hafta): izole gate sürücü, DC bara, termal tasarım
13. **P13 — GaN yarım köprü buck** (5–6 hafta): yüksek frekans layout, hızlı kenar ölçümü
14. **P14 — Boost PFC** (8–10 hafta): şebeke harmonikleri, ortalama akım modu, yüksek gerilim

## Her projede izlenecek döngü

Her proje aynı 10 adımla yürür. Öğrenmenin çoğu 3. ve 9. adımda olur: hesabınızla ölçümünüz arasındaki fark size neyi bilmediğinizi gösterir.

1. **Gereksinim yaz:** giriş/çıkış gerilimi, akım, verim hedefi, boyut. Yarım sayfa yeter.
2. **Teoriyi oku:** yalnızca bu projenin ihtiyaç duyduğu kadar. Her projede "Önce çalış" listesi var.
3. **Hesap tablosu:** bileşen seçimi, kayıplar, termal. Excel ya da Python, ama her projede kalıcı bir şablon olarak büyüsün.
4. **Simülasyon:** LTspice'ta güç katı, gerekirse SIMetrix/SIMPLIS ya da PLECS'te kontrol döngüsü.
5. **Şematik + gözden geçirme:** kendi kontrol listenizi tutun ve her projede yaptığınız hatayı listeye ekleyin.
6. **Layout + gözden geçirme:** gönderilmeden önce bir gün bekleyip tekrar bakın. Mümkünse forumlarda ya da tecrübeli birine gösterin.
7. **Üretim:** PCB ve şablon (stencil) siparişi, montaj.
8. **Bring-up:** akım sınırlı kaynak, önce kontrol katı, sonra düşük gerilimde güç katı, kademeli artış.
9. **Ölçüm ve karşılaştırma:** verim, ripple, dalga şekilleri, sıcaklık. Her ölçümü hesapla yan yana koyun.
10. **Rapor ve rev2:** 1–2 sayfalık not + GitHub'a şematik, layout ve ölçümler. Ciddi bir hata varsa rev2 yapın: ikinci revizyon ilkinden daha çok öğretir.

**Kural:** Hesap ile ölçüm arasındaki fark %15'i geçiyorsa nedenini bulmadan sonraki projeye geçmeyin.

## Faz 1 — Temel ve ölçüm altyapısı

Bu fazda hem kart tasarlama akışını öğrenirsiniz hem de sonraki projelerde kullanacağınız test aracını kendiniz yaparsınız.

### P1 — Elektronik yük (sabit akım dummy load)

**Hedef:** 0–5 A ayarlanabilir sabit akım, 30 V'a kadar, 50 W sürekli, soğutuculu ve fanlı. Op-amp + N-kanal MOSFET + shunt direnç. İsteyenler için harici sinyal girişi (yük basamağı testleri için).

**Önce çalış:** op-amp geri besleme ve kararlılık, MOSFET'in doğrusal bölgede çalışması, SOA eğrisi, termal direnç hesabı.

**Öğreneceklerin:**

- KiCad'in buştan sona akışı: şematik, footprint, layout, DRC, Gerber, sipariş.
- MOSFET SOA: modern trench MOSFET'ler doğrusal bölgede beklenenden çabuk yanar. Doğrusal çalışmaya uygun MOSFET seçmeyi öğrenirsiniz.
- Op-amp + MOSFET döngüsünde gate kapasitesinin yarattığı salınım ve bunun kompanzasyonu.
- Termal tasarım: soğutucu seçimi, jonksiyon sıcaklığı hesabı.
- Shunt dirençte Kelvin bağlantı.

**Başarı ölçütü:** akım doğruluğu ±%2; 50 W'ta 30 dakika kararlı; akım basamağında salınım yok.

- [ ] P1 tamamlandı

### P2 — Entegre buck regülatör kartı

**Hedef:** 12–24 V giriş, 5 V / 3 A çıkış. FET'leri içinde olan senkron buck entegresi (TI, ADI, MPS gibi üreticilerin yaygın parçalarından biri).

**Önce çalış:** buck çalışma prensibi, volt-saniye dengesi, ripple hesabı, indüktör ve kondansatör seçimi.

**Öğreneceklerin:**

- Datasheet'teki tasarım prosedürünü ve layout önerisini okuyup uygulamak.
- Hot loop: giriş MLCC'sinin entegreye mesafesi ve bunun ringing'e etkisi.
- MLCC DC bias kaybı: 10 µF yazıp 5 V'ta 4 µF alan kondansatör.
- Doğru ripple ölçümü: yaylı toprak ucu, 20 MHz bant sınırı.
- Verim eğrisi çıkarmak (P1 yüküyle, iki multimetreyle eşzamanlı ölçüm).
- Termal kamerayla sıcak noktaları bulmak.

**Başarı ölçütü:** verim eğrisi datasheet'e ±%3 yakın; çıkış ripple'ı %1'in altında.

**Bonus:** Aynı devreyi 2 katman ve 4 katman olarak yapıp ringing ve verimi karşılaştırın.

- [ ] P2 tamamlandı

## Faz 2 — DC-DC güç katı ve kontrol

Ana alanınızın çekirdeği bu faz: güç katını kendiniz kurar, kontrol döngüsünü kendiniz tasarlar ve sonunda dijitale taşırsınız.

### P3 — Ayrık senkron buck güç katı

**Hedef:** 12 V → 5 V / 10 A, 300–500 kHz. Harici FET süren bir buck kontrolcü + kendi seçtiğiniz iki MOSFET. Aynı devrenin iki farklı layout'u: biri iyi, biri bilerek uzun hot loop'lu.

**Önce çalış:** MOSFET anahtarlama süreci (Miller plato), anahtarlama ve iletim kayıpları, bootstrap devresi, dead-time.

**Öğreneceklerin:**

- MOSFET seçimi: üst FET'te Qg/Qgd, alt FET'te Rds(on) neden önemlidir.
- Kayıp hesabı: iletim, anahtarlama, gate sürüş, dead-time'da body diyot, Qrr, Coss kayıpları. Hesap tablosunun ilk ciddi sürümü.
- Switch node ringing'ini ölçmek, parazitik L ve C'yi bulmak, RC snubber hesaplamak.
- Termal via dizileri ve bakır alanıyla FET soğutma.
- İyi ve kötü layout arasındaki farkı kendi gözünüzle görmek.

**Başarı ölçütü:** hesaplanan ve ölçülen toplam kayıp arasında en fazla %15 fark; iyi layout'ta switch node aşımı Vin'in %20'sinden az; iki layout'un karşılaştırmalı raporu.

- [ ] P3 tamamlandı

### P4 — Boost dönüştürücü ve döngü kompanzasyonu

**Hedef:** 12 V → 24 V / 2 A, tepe akım modlu kontrolcü. Kompanzasyon elemanlarını datasheet'in hesap aracıyla değil elle hesaplayın, sonra kartta ölçün.

**Önce çalış:** küçük sinyal modelleme, akım modu kontrol, sağ yarı düzlem sıfırı (RHPZ), eğim kompanzasyonu, Type II kompanzatör. Erickson'un kitabının kontrol bölümleri tam bu projenin konusu.

**Öğreneceklerin:**

- Bode diyagramından kesim frekansı ve faz payı seçmek; RHPZ'nin bant genişliğini neden sınırladığı.
- Döngüyü simülasyonda (SIMPLIS ya da LTspice AC analiz) ve kartta ölçmek. Kartta enjeksiyon direnci için yer bırakmayı alışkanlık haline getirin.
- Yük basamağı testi ve faz payıyla aşım arasındaki ilişki.

**Başarı ölçütü:** ölçülen faz payı 45°'nin üzerinde ve hesaptan en fazla 10° farklı; yük basamağında salınımsız toparlanma.

- [ ] P4 tamamlandı

### P5 — Dijital kontrollü buck ve kontrol kartı

**Hedef:** 24 V → 12 V / 5 A buck, kontrol tamamen MCU'da. İki ayrı kart tasarlayın: yarım köprü güç kartı + yeniden kullanılabilir MCU kontrol kartı (STM32G4 ya da TI C2000). Bu kontrol kartı P9–P11'de motor sürücülerinde de kullanılacak, bağlantı noktalarını buna göre planlayın.

**Önce çalış:** ayrıklaştırma (Tustin), 2P2Z kompanzatör, ADC örnekleme ve anti-aliasing, seçtiğiniz MCU'nun yüksek çözünürlüklü PWM birimi.

**Öğreneceklerin:**

- PWM ile ADC'yi senkronlamak: akımı ripple'ın ortasında örneklemek.
- P4'te elle tasarladığınız analog kompanzatörü dijitale çevirmek ve gecikmenin faz payını nasıl yediğini görmek.
- Donanım koruması: komüparatörle PWM'i yazılımdan bağımsız kesmek.
- Soft-start, durum makinesi, hata yönetimi.
- İki kartlı sistemde analog ve güç toprağının konnektör üzerinden yönetimi.

**Başarı ölçütü:** dijital döngü kararlı ve ölçülen Bode, P4'teki analog sonuçla karşılaştırılmış; aşırı akım koruması yazılım donduğunda da çalışıyor.

- [ ] P5 tamamlandı

## Faz 3 — İzole dönüştürücüler

Bu fazda manyetik tasarımı ve izolasyonu öğrenirsiniz. Önce düşük gerilimde başlayın, şebekeye ancak P6'yı bitirdikten sonra geçin.

### P6 — Düşük gerilim flyback

**Hedef:** 18–36 V giriş → 12 V / 2,5 A izole çıkış (30 W). TL431 + optokuplör geri beslemesi. Trafoyu kendiniz tasarlayıp bobin gövdesine (EE ya da EFD) elle sarın.

**Önce çalış:** flyback çalışması (CCM/DCM), hava aralıklı çekirdek tasarımı (AL, Bmax, sarım oranı), kaçak endüktans, RCD clamp. Kaynak: McLyman ve üreticilerin flyback tasarım uygulama notları.

**Öğreneceklerin:**

- Trafo tasarımı baştan sona: çekirdek seçimi, sarım sayısı, tel kesiti, sarım sırası (sandviç sarım).
- LCR metreyle primer endüktansı ve (sekonder kısa devreyken) kaçak endüktansı ölçmek.
- RCD clamp tasarımı ve FET üzerindeki gerilim zirvesini ölçmek.
- Opto + TL431 döngüsü: optokuplörün CTR'si ve kendi kutbu döngüyü nasıl etkiler.
- Primer ve sekonder arasında fonksiyonel izolasyon mesafesi.

**Başarı ölçütü:** çıkış regülasyonu ±%2; verim %85'in üzerinde; FET gerilim zirvesi anma değerinin %80'inin altında; trafo sıcaklık artışı 40 °C'nin altında.

- [ ] P6 tamamlandı

### P7 — Şebeke beslemeli flyback

**Hedef:** 85–265 VAC → 12 V / 1,5–2 A (\~20 W). İlk şebeke projesi olduğu için FET'i içinde olan bir flyback entegresi kullanın. Kutulanabilir boyutta, gerçek ürün gibi tasarlayın.

**Önce çalış:** güvenlik bölümü (aşağıda), IEC 62368-1'de izolasyon sınıfları ve creepage/clearance, EMI filtresi (X ve Y kondansatör, ortak mod bobini), iletilen emisyon ölçümü ve LISN.

**Öğreneceklerin:**

- Giriş katı: sigorta, NTC ile ani akım sınırlama, köprü doğrultucu, bulk kondansatör boyutlandırma.
- Güçlendirilmiş izolasyon: primer-sekonder arasında kart üzerinde yarık (slot) açmak, mesafeyi standarttan hesaplamak.
- EMI filtresi tasarımı ve Y kondansatörün rolü.
- LISN + spektrum analizörle (ucuz bir analizör de yeterli) ilk ön uyumluluk ölçümü.
- Boşta çalışma (standby) gücü.

**Başarı ölçütü:** iletilen emisyonda CISPR 32 Class B sınırına karşı en az 6 dB pay; boşta tüketim 100 mW'ın altında; tüm giriş aralığında regülasyon.

- [ ] P7 tamamlandı

### P8 — LLC rezonans dönüştürücü

**Hedef:** 48 V → 12 V, 150–200 W, yarım köprü LLC, sekonderde senkron doğrultma. Düşük giriş gerilimi sayesinde rezonansı yüksek gerilim tehlikesi olmadan öğrenirsiniz. Kontrol için bir LLC entegresi ya da P5 kontrol kartı kullanılabilir.

**Önce çalış:** FHA (temel harmonik yaklaşımı), rezonans tankı (Lr, Cr, Lm), kazanç eğrisi, ZVS koşulları.

**Öğreneceklerin:**

- Kazanç eğrisinden Lm/Lr oranını seçmek ve giriş/yük aralığını karşılamak.
- ZVS'yi osiloskopta doğrulamak: gate sinyali ve drain gerilimini birlikte izlemek.
- Kaçak endüktansı rezonans endüktansı olarak kullanan trafo ya da ayrı Lr.
- Senkron doğrultma zamanlaması ve hafif yükte burst modu.

**Başarı ölçütü:** %20–100 yük aralığında ZVS doğrulanmış; tam yükte verim %94'ün üzerinde.

- [ ] P8 tamamlandı

## Faz 4 — Motor sürücüleri

İkinci ana alanınız. P5'te yaptığınız kontrol kartı burada tekrar kullanılır, böylece donanım ve yazılım birikimi projeden projeye taşınır.

### P9 — Fırçalı DC motor sürücü

**Hedef:** 12–24 V, 10 A H-köprü; dört ayrık MOSFET + yarım köprü gate sürücü entegresi; akım ölçümü; enkoderli bir fırçalı DC motor. Kontrol P5 kartından.

**Önce çalış:** DC motorun elektriksel ve mekanik modeli (R, L, Ke, Kt, J), H-köprü PWM modları, kaskad kontrol (iç akım döngüsü, dış hız döngüsü).

**Öğreneceklerin:**

- Motor parametrelerini kendiniz ölçmek: R ve L'yi LCR metreyle, Ke'yi motoru döndürüp üretilen gerilimden.
- Unipolar ve bipolar PWM farkı, akım ripple'ının PWM frekansına bağlılığı.
- Ölçtüğünüz R ve L'den akım döngüsü PI kazançlarını hesaplamak (kutup-sıfır sadeleştirme).
- Frenlemede enerjinin DC baraya geri gelmesi ve bara geriliminin yükselmesi.

**Başarı ölçütü:** hız kontrolü ±%1; akım sınırı yük altında çalışıyor; fren sırasında bara gerilimi güvenli sınırda.

- [ ] P9 tamamlandı

### P10 — 3 fazlı BLDC sürücü (donanım + 6 adımlı kontrol)

**Hedef:** 24 V, 15–20 A, 3 fazlı inverter. Bootstrap'lı 3 fazlı gate sürücü, üç alt taraf shunt + akım yükselteçleri, bara ve faz gerilimi ölçümü (P11'deki sensörsüz kontrol için), Hall ve enkoder girişleri, NTC. 2 oz bakır, soğutucu.

**Önce çalış:** BLDC çalışma prensibi, Hall ile 6 adımlı komütasyon, 3 faz inverter layout'u, koruma devreleri.

**Öğreneceklerin:**

- Fazlar arasında simetrik layout, yüksek akım yolları, gate sürücünün yerleşimi.
- Shunt'tan ADC'ye temiz analog yol: güç ve sinyal bölgelerinin ayrılması.
- Akım örneklemesini PWM'e göre doğru anda yapmak (alt FET iletimdeyken).
- Donanım koruması: aşırı akım komparatörü → PWM'i anında kesme, UVLO, aşırı sıcaklık.
- Yük altında termal ölçüm ve soğutucu doğrulaması.

**Başarı ölçütü:** 15 A sürekli akımda termal denge ölçülmüş; akım sınırlı kaynakla yapılan kontrollü kısa devre testinde kart sağlam kalıyor.

- [ ] P10 tamamlandı

### P11 — FOC yazılımı (P10 kartında)

**Hedef:** P10 kartında kendi yazdığınız FOC: önce enkoderli, sonra sensörsüz. Gerekirse P10'un rev2'sini bu aşamada yapın.

**Önce çalış:** Clarke ve Park dönüşümleri, SVPWM, d-q eksen modeli, sensörsüz gözlemciler (back-EMF tabanlı, kayan mod ya da akı gözlemcisi).

**Öğreneceklerin:**

- Enkoder hizalaması ve elektriksel açı hesabı.
- d ve q akım döngülerini ayarlamak; P9'daki parametre ölçüm yöntemini burada da kullanmak.
- Açık çevrim kalkış → sensörsüz kapalı çevrime geçiş.
- Üreticilerin hazır FOC kütüphaneleriyle (ST MCSDK, TI motor kontrol SDK'ları) kendi kodunuzu karşılaştırmak.

**Başarı ölçütü:** kendi FOC kodunuzla kararlı hız kontrolü; sensörsüz modda nominal hızın %10–100 aralığında çalışma; faz akımı sinüs biçiminde.

- [ ] P11 tamamlandı

### P12 — 48 V yüksek güç inverter

**Hedef:** 48 V, 50 A ve üzeri (\~2 kW), paralel MOSFET'ler ya da güç modülü, izole gate sürücü, DC bara kondansatör bankası, fren chopper'ı, CAN haberleşmesi. 3–4 oz bakır ya da bus bar.

**Önce çalış:** izole gate sürücüler ve desatürasyon algılama, DC bara kondansatörü ripple akımı hesabı (film + elektrolitik), paralel MOSFET'lerde akım paylaşımı, soğutucu ve termal arayüz malzemesi seçimi.

**Öğreneceklerin:**

- Yüksek akımda parazitik endüktansın etkisi: düşük endüktanslı bara tasarımı.
- Paralel FET'lerde simetrik gate ve güç yolları.
- Hızlı kısa devre koruması ve yumuşak kapama.
- Termal tasarımı hesaplamak ve yük altında doğrulamak.

**Başarı ölçütü:** tam yükte termal denge hesapla uyumlu; kısa devrede sürücü birkaç mikrosaniye içinde güvenli şekilde kapanıyor; frenlemede bara gerilimi chopper ile sınırlanıyor.

- [ ] P12 tamamlandı

## Faz 5 — İleri konular

Bu fazda sektörün gittiği yöne (geniş bant aralıklı yarı iletkenler) ve şebeke taraflı güç dönüşümüne geçersiniz.

### P13 — GaN yarım köprü buck

**Hedef:** 48 V → 12 V / 10 A, 500 kHz–1 MHz, GaN FET'ler ve GaN'a uygun gate sürücü. Aynı frekansta silisyum MOSFET'li versiyonla karşılaştırın.

**Önce çalış:** GaN FET'lerin özellikleri (body diyot yok, düşük gate gerilim sınırı), GaN üreticilerinin güç döngüsü layout'u üzerine uygulama notları, yüksek bant genişlikli ölçüm.

**Öğreneceklerin:**

- Alt katmandaki dönüş yolunu kullanarak güç döngüsü endüktansını en aza indirmek.
- Gate gerilimini sınır içinde tutmak; gate döngüsündeki ringing'in riski.
- Nanosaniye mertebesindeki kenarları doğru ölçmek: prob bant genişliği ve tip-barrel ölçüm.
- Frekans artışının manyetik boyutu ve kayıpları nasıl değiştirdiği.

**Başarı ölçütü:** switch node aşımı %10'un altında; aynı frekansta silisyum versiyona göre ölçülmüş verim avantajı.

- [ ] P13 tamamlandı

### P14 — Boost PFC

**Hedef:** 85–265 VAC → \~400 V DC, 300 W, CCM boost PFC kontrolcüsü. Yük olarak güç dirençleri kullanın (P1 yükü bu gerilim için uygun değil). Bu projenin çıkışı ölümcül gerilimdir: başlamadan güvenlik bölümünü tekrar okuyun.

**Önce çalış:** güç faktörü ve THD, ortalama akım modu kontrol, yavaş gerilim döngüsü (yaklaşık 10 Hz) ve nedeni, IEC 61000-3-2 harmonik sınırları.

**Öğreneceklerin:**

- İç akım döngüsü ve dış gerilim döngüsünün bant genişliği ayrımı.
- Bulk kondansatör boyutlandırma: ripple ve tutma (hold-up) süresi.
- Ani akım sınırlama ve bypass diyodu.
- Yüksek gerilimde creepage, deşarj dirençleri ve güvenli çalışma düzeni.

**Başarı ölçütü:** tam yükte güç faktörü 0,98'in üzerinde; THD %10'un altında; kapatıldıktan sonra bulk kondansatör güvenli sürede deşarj oluyor.

- [ ] P14 tamamlandı

### Seçmeli projeler

Ana yol bittikten sonra ilginize göre seçin.

| Proje | Ön koşul | Ne öğretir |
| --- | --- | --- |
| Faz kaydırmalı tam köprü (PSFB), 48 V → 12 V | P8 | ZVS'nin farklı bir yolu, büyük güçlerde izole DC-DC |
| Tek fazlı şebekeden bağımsız invertör | P11 | SPWM, LC çıkış filtresi, AC gerilim döngüsü |
| GaN'lı totem-pole PFC | P13, P14 | Köprüsüz PFC, dijital kontrolde sıfır geçiş yönetimi |
| Güneş paneli MPPT dönüştürücü (DC baraya) | P5 | MPPT algoritmaları, değişken kaynakla çalışma |
| LED sürücü | P2 | Sabit akım kontrolü, PWM ve analog dimming |

## Ekipman: hangi projede ne gerekir

Ekipmanı başta toplu almak yerine projeler ilerledikçe alın. Liste, ilk gerektiği projeye göre sıralıdır.

| Ekipman | İlk gerektiği proje | Not |
| --- | --- | --- |
| Osiloskop (4 kanal, 100–200 MHz) | P1 | En önemli yatırım. 4 kanal motor sürücülerde gerekli. |
| Akım sınırlı laboratuvar güç kaynağı (30 V / 5 A) | P1 | P9'dan itibaren 60 V / 10 A ve üzeri gerekir. |
| Lehim istasyonu, sıcak hava, mikroskop ya da büyüteç | P1 | QFN ve küçük pasifler için. |
| İki multimetre | P2 | Giriş ve çıkışı eşzamanlı ölçerek verim hesabı için. |
| Elektronik yük | P2 | P1'de kendiniz yapıyorsunuz. |
| Yaylı toprak uçları | P2 | Ripple ve switch node ölçümü için şart, çok ucuz. |
| Termal kamera | P2 | Giriş seviyesi modeller yeterli. |
| Akım probu | P3 | Alternatif: kart üzerinde ölçüm için shunt bırakmak. |
| LCR metre | P6 | Trafo, kaçak endüktans ve motor parametreleri için. P4'te de işe yarar. |
| Frekans yanıt analizörü (FRA) | P4 | Ucuz alternatif: fonksiyon jeneratörü + osiloskopla nokta nokta ölçüm. |
| Diferansiyel prob | P7 | Şebeke taraflı ölçümlerde zorunlu. |
| İzolasyon trafosu + varyak | P7 | Şebeke projelerinde güvenlik için zorunlu. |
| LISN + spektrum analizörü | P7 | İletilen emisyon ön uyumluluk ölçümü için. |
| Motorlar (enkoderli fırçalı DC, BLDC/PMSM) | P9 | P12 için daha güçlü bir motor ya da dinamometre düzeneği. |
| Güç dirençleri yük bankası | P12 | P14'te yüksek gerilim yükü olarak da kullanılır. |

## Güvenlik kuralları

P7, P12 ve P14 hata affetmeyen projelerdir; bu kurallar bu projelerden önce alışkanlık haline gelmiş olmalı.

- Şebeke taraflı devreleri her zaman izolasyon trafosu üzerinden besleyin. Osiloskop toprağını şebeke taraflı bir noktaya asla bağlamayın; diferansiyel prob kullanın.
- Yüksek gerilimli kondansatörler kapatıldıktan sonra da ölümcül enerji tutar. Karta dokunmadan önce gerilimi ölçerek doğrulayın; tasarımlara deşarj dirençleri koyun.
- Bring-up'ı her zaman düşük gerilim ve akım sınırıyla başlatın, kademeli artırın.
- Gerilim altındaki karta tek elle çalışın; çalışma alanında sigortalı ve acil kesme anahtarlı bir priz kullanın.
- Patlama ihtimaline karşı gözlük takın: elektrolitik kondansatörler ve FET'ler yüksek akımda parçalanabilir.
- Yüksek gerilimli projelerde yalnız çalışmamaya çalışın.
