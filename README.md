# ALTAY – 1:72 3D baskı maketi

> **Baskı öncesi** · [Güncel parça ayarları ve 3MF dosyaları](BASKI.md). Aşağıdaki yön, destek veya kenarlık önerileri farklıysa güncel tabloyu kullanın.

> **Uyarı:** Bu, kişisel ve hayran yapımı bir maket çalışmasıdır. BMC, SSB, ASELSAN, Türk Silahlı Kuvvetleri veya başka bir resmi kurumla bağlantısı yoktur, onlar tarafından onaylanmamıştır.
> Model gerçek tankın birebir kopyası değildir. Ölçüler ve detaylar kamuya açık fotoğraf ve kaynaklardan tahminle çıkarıldı; özellikle kule tavanındaki ekipman yerleri ile AKKOR ve sis havanı sayıları kesin değildir.
> Teknik veri ya da referans olarak kullanılmamalıdır.

Türkiye'nin ana muharebe tankı **ALTAY**'ın 3D yazıcıda basılabilir, detaylı maketi.
Resmi değildir; hobi projesidir. BMC'nin ya da başka bir kurumun dosyası kullanılmamıştır.
Model, kamuya açık ölçülerden ve BMC'nin yandan ürün fotoğrafındaki oranlardan sıfırdan kodla kuruldu.

**Sürüm:** 28 Ekim 2025'te teslim edilen seri üretim aracı. Dış görünüş, teslim törenindeki fotoğraflara göre
tahminle güncellendi ([Anadolu Ajansı haberi](https://www.aa.com.tr/tr/savunma-sanayisi/altay-tanki-nin-seri-uretiminde-2026-sonundan-itibaren-yerli-guc-grubuna-gecilmesi-planlaniyor/3728959)).

![3/4 görünüm](render_34.png)

## Ölçüler (1:72)

| | Gerçek | Maket |
|---|---|---|
| Topla uzunluk | ~10,8 m | 14,9 cm |
| Gövde uzunluğu | 7,3 m | 10,1 cm (arka kafes sepeti hariç) |
| Genişlik | 3,9 m | 5,4 cm |
| Yükseklik (silah istasyonu dahil, anten ve direk hariç) | ~3,3 m (fotoğraftan tahmin) | 4,5 cm |

Kaynak: Wikipedia (gövde 7,3 m, genişlik 3,9 m; verilen 2,6 m yükseklik kule üstü ekipmanı kapsamaz),
oranlar BMC ürün fotoğrafından ve teslim töreni karelerinden.

## Detaylar

**Yürüyen aksam:** her yanda 7 çift yol tekerleği (halka oluklu jant, cıvatalar, basamaklı göbek, lastik bandaj),
tekerleklerin arkasında süspansiyon kolları, dişli tahrik tekerleği ve avare teker (göbek cıvataları),
baklalı ve pabuç oluklu palet.

**Yan etekler:** alt kenarı tekerleklerin üstünde biter, 7 yol tekeri açıkta kalır. Önde cıvatalı zırh modülleri,
arkada ızgara görünümlü slatlar, etek altı basamakları, ön ve arka paçalık, çamurluk üstü takım kutusu kapakları,
panjurlu egzoz ağzı.

**Gövde:** motor güvertesi ızgaraları ve çerçeveleri, yakıt kapakları, sürücü kapağı (menteşe, tutamak,
periskoplar), ızgara panelleri arasında kule altına gelen iki ince çıta, far grubu ve korumaları, ön siper, çekme kulakları ve halatlar, mapalar, ek çizgileri ve
cıvata sıraları, arkada dışa taşan kafes sepeti ve iki ucunda 45° konsol.

**Kule:** ok ucu biçiminde eğik ön zırh, cıvatalı yan ve ön modüller, radar panelleri, tavan kapak çizgileri,
komutan/doldurucu kapakları ve periskopları, komutan periskobu ve nişancı nişangahı (siperlikli camlar),
yüksek boyunlu uzaktan komutalı silah istasyonu (12,7 mm, optikler, mühimmat kutusu), direk üstünde
2 AKKOR fırlatıcısı, bustle'ın iki üst kenarında 8'er sis havanı, yan kafesler, 2 anten ve bir sensör direği,
lazer uyarı sensörleri, mapalar ve tutamaklar.

**Top:** 120 mm L55; duman tahliye, termal kılıf bantları ve ek çizgileri, cıvata halkası, namlu ağzı ve
referans aynası.

## Boya

Teslim edilen araçtaki üç renkli kamuflaj: koyu yeşil zemin üzerine büyük, yumuşak kenarlı kahverengi ve siyah
lekeler (gövde, etek, kule ve top gömleği). Paletler koyu metal, tekerlek bandajları siyah, jantlar koyu yeşil,
optikler koyu cam. Lekelerin yeri fotoğraflardan birebir alınmadı. Renkler yalnızca renkli dosyalarda (OBJ/GLB)
ve renderlarda vardır; baskı STL'leri tek parçadır.

## Klasörler

- `renksiz_STL/` – baskı dosyaları: `1_govde.stl` … `7_top.stl` (7 parça, her biri baskı yönünde, tablası z=0) ve `8_stand.stl` (sergileme standı, ön yüzün sağ altında küçük `OTS` imzalı)
- `STEP/8_stand.step` – stand STEP
- `renkli_OBJ/`, `renkli_GLB/` – renkli modeller: `0_altay_tamami` ve her baskı parçası için bir dosya (monte konumunda)
- `render_*.png`, `kontrol_*.png` – görseller (`render_parcalar.png`: parçaların patlatılmış görünümü)
- `altay.blend` – Blender sahnesi
- `altay.py`, `altay_blender.py` – modeli üreten kodlar
- `stand_pocket.py`, `stand.py` – stand (`stand_pocket.json`, `stand_olcu.json` çıktılarıdır): sırası aşağıda "Yeniden üretme" bölümünde (text-to-cad, build123d)

## Baskı

Model 7 parçadır. Hepsi destek olmadan, tablaya bastığı yüzde basılır; STL dosyaları zaten baskı yönündedir (tabla z=0).

| Parça | Dosya | Baskı yönü | Destek |
|---|---|---|---|
| 1 | `1_govde.stl` | karnı üstünde düz (arka sepetin iki konsolu da tablaya iner) | yok |
| 2 | `2_yuruyen_aksam_sol.stl` | gizli iç levhası (gövdeye bakan yüz) tablada yatık | yok |
| 3 | `3_yuruyen_aksam_sag.stl` | aynı, sağ taraf | yok |
| 4 | `4_yan_etek_sol.stl` | etek dış yüzü tablada, çamurluk rafı dik duvar gibi yukarı çıkar | yok |
| 5 | `5_yan_etek_sag.stl` | aynı, sağ taraf | yok |
| 6 | `6_kule.stl` | tabanı üstünde düz (top yok) | yok |
| 7 | `7_top.stl` | arka düz yüzü (Ø5,8 mm) üstünde dik, namlu ağzı yukarı | yok |

- 0,4 mm nozul, 0,12 mm katman önerilir. Anten çubukları incedir (uçta Ø≈0,83 mm, tabanda Ø≈1,1 mm); dikkatli sökün.
- Gövdenin arkasındaki iki konsol tablada küçücük bir ayakla başlar; ilk katmanda kopmamaları için kenar (brim) kullanabilirsiniz.
- Top (7) 6 cm boyunda ve tabla teması 21 mm²: kenar (brim) kullanın.
- Kuledeki (6) yamuk kesitli pim yatay, 3,6 mm'lik bir çıkıntıdır; alt yüzü hafif sarkarsa maket bıçağıyla düzeltin.
- Her parçanın gizli bir yüzünde 0,3 mm girintili yazı vardır: `GOVDE` (karnın altı), `KULE` (kule tabanı), `SOL`/`SAG` (yürüyen aksamda gövdeye bakan yüzde avare tekerin içi, yan etekte rafın iç kenarı).
- Pimler Ø2,0 mm, delikler Ø2,2 mm (0,1 mm boşluk); yalnız yürüyen aksamın arka pimi Ø1,6 mm (deliği Ø1,8 mm), ön pimi Ø2,4 mm (deliği Ø2,6 mm), delik pimden 0,4 mm derindir. Yapıştırıcıyı pimlere sürün.
- **Stand:** 170×75×12 mm düz blok, tabandan basılır; tank palet yuvalarına oturur (0,8 mm derin, 0,3 mm boşluk). Ön yüzdeki yazı 0,6 mm kabartmadır.
- Silah istasyonunun namlusu (Ø1,25 mm) 45° beşik üstündedir, serbest ucu 1,2 mm'dir; AKKOR tüplerinin altında 45° kuşak vardır.
- 45°'den yatık tek uçlu çıkıntı yalnız geçme pimlerindedir (gövdede 3 mm, kulede yamuk pim 3,6 mm).
- Yüzey detayı: çizgi genişliği çoğunlukla 0,44 mm ve üstü (bazı kenar ve uçlar daha ince, yer yer basılmayabilir), cıvata çapı en az 0,46 mm, girinti 0,28 mm, kabartma 0,3-0,42 mm. 0,12 mm katmanla basın, astarı ince atın.
- Boya: koyu yeşil zemin, kahverengi ve siyah lekeler; paletler koyu metal/gri, tekerlek bandajları siyah, optikler parlak siyah.

## Montaj sırası

1. **Yürüyen aksamlar (2, 3):** gövdenin yan duvarındaki 2'şer pime takın. Arka pim ince (Ø1,6 mm) ve 1,5 mm daha yukarıdadır, ön pim kalındır (Ø2,4 mm); sol aksam yalnız sol tarafa ve düz oturur.
2. **Yan etekler (4, 5):** raftaki 2'şer pimi gövde duvarındaki deliklere sokun. Etek, yürüyen aksamın üstünden geçer ve onunla temas etmez.
3. **Kule (6):** tabanındaki Ø4,5 mm delik gövdedeki kule pimine geçer; kule dönebilir kalsın diye yapıştırmayın.
4. **Top (7):** namlunun arkasındaki yuvayı kalkandaki yamuk pime (alt yüzü 2,8 mm, üstü 0,8 mm, boyu 1,4 mm, çıkıntı 3,6 mm; yuva 4 mm derin, her yanda 0,2 mm boşluk) geniş yüz altta olacak şekilde geçirin; yalnız tek yönde girer.

## Yeniden üretme

```
python altay.py .
python stand_pocket.py
cad server start
cad run stand.py
cad model export <id> STEP/8_stand.step
cad model export <id> renksiz_STL/8_stand.stl --tolerance 0.005
blender --background --factory-startup --python altay_blender.py -- .
```
`<id>`, `cad run stand.py` çıktısındaki `id:` satırıdır. `cad run` STL/STEP yazmaz, dışa aktarma ayrıca gerekir; `cad server` zaten açıksa `start` atlanır.
Gereken: Python 3 + `manifold3d`, `numpy`; Blender 4.2 veya üstü.

## Lisans

- Kod (`*.py`): MIT – bkz. `LICENSE`
- Modeller, görseller ve belgeler: CC BY 4.0 – bkz. `LICENSE-MODELS`

"ALTAY" adı ve gerçek tankın tasarımı ilgili hak sahiplerine aittir; bu proje resmi değildir.
