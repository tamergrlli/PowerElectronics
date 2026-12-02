# Konu notlarının kaynağı

`Konular/` altındaki PDF notlar buradaki HTML dosyalarından üretilir. Notu düzeltmek için HTML'i düzenleyip yeniden derleyin:

```powershell
python build.py            # hepsi
python build.py 02_bode    # tek not
```

- Gerekenler: Python 3 (ek paket yok) ve Microsoft Edge ya da Chrome (PDF'e baskı için).
- Şematik ve grafik sözdizimi `build.py` dosyasının başında anlatılıyor (`<pre class="sch">`, `<pre class="plot">`).
- Stil: `notlar.css`. Her HTML'deki `<meta name="out">` PDF'in nereye yazılacağını belirler.
