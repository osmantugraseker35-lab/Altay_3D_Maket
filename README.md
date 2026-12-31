[English](#english) · [Türkçe](#turkce)

![3/4 görünüm](render_34.png)

<a id="english"></a>

# ALTAY – 1:72 3D-printable model

> **Before printing** · [Current per-part settings and 3MF files](BASKI.md). If the orientation, support or brim advice below differs, use the current table.

> **Warning:** This is a personal, fan-made model project. It is not connected with or approved by BMC, SSB, ASELSAN, the Turkish Armed Forces or any other official body.
> The model is not an exact copy of the real tank. Dimensions and details were estimated from public photos and sources; in particular, the positions of equipment on the turret roof and the numbers of AKKOR and smoke launchers are not certain.
> Do not use it as technical data or reference.

A detailed, 3D-printable model of Türkiye's main battle tank **ALTAY**.
Unofficial; a hobby project. No files from BMC or any other organisation were used.
The model was built from scratch in code from public dimensions and the proportions in BMC's side-view product photo.

**Version:** the series production vehicle delivered on 28 October 2025. The exterior was updated by estimate from photos of the delivery ceremony
([Anadolu Agency news item](https://www.aa.com.tr/tr/savunma-sanayisi/altay-tanki-nin-seri-uretiminde-2026-sonundan-itibaren-yerli-guc-grubuna-gecilmesi-planlaniyor/3728959)).

## Size (1:72)

| | Real | Model |
|---|---|---|
| Length with gun | ~10.8 m | 14.9 cm |
| Hull length | 7.3 m | 10.1 cm (rear cage basket not included) |
| Width | 3.9 m | 5.4 cm |
| Height (with weapon station, without antennas and mast) | ~3.3 m (estimated from photos) | 4.5 cm |

Source: Wikipedia (hull 7.3 m, width 3.9 m; the stated height of 2.6 m does not include the equipment on top of the turret),
proportions from the BMC product photo and delivery ceremony frames.

## Details

**Running gear:** 7 pairs of road wheels on each side (rims with ring groove, bolts, stepped hub, rubber tyre),
suspension arms behind the wheels, toothed drive sprocket and idler (hub bolts),
linked track with grooved pads.

**Side skirts:** the lower edge ends above the wheels, leaving the 7 road wheels exposed. Bolted armour modules at the front,
grille-like slats at the rear, steps under the skirt, front and rear mud flaps, stowage box lids on the fenders,
louvred exhaust outlet.

**Hull:** engine deck grilles and frames, fuel caps, driver's hatch (hinge, handle,
periscopes), two thin strips between the grille panels that run under the turret, headlight clusters and guards, front mudguard, towing eyes and cables, lifting eyes, seam lines and
bolt rows, a cage basket jutting out at the rear with a 45° bracket at each end.

**Turret:** arrowhead-shaped sloped front armour, bolted side and front modules, radar panels, roof hatch lines,
commander/loader hatches and periscopes, commander's periscope and gunner's sight (hooded glass),
high-necked remote weapon station (12.7 mm, optics, ammunition box), 2 AKKOR launchers on the mast,
8 smoke launchers on each of the two upper edges of the bustle, side cages, 2 antennas and one sensor mast,
laser warning sensors, lifting eyes and handles.

**Gun:** 120 mm L55; fume extractor, thermal sleeve bands and seam lines, bolt ring, muzzle and
reference mirror.

## Paint

The three-colour camouflage of the delivered vehicle: large, soft-edged brown and black patches on a dark green base
(hull, skirt, turret and gun mantlet). Tracks dark metal, wheel tyres black, rims dark green,
optics dark glass. Patch positions were not copied exactly from photos. Colours exist only in the colour files (OBJ/GLB)
and renders; the print STLs are single bodies.

## Folders

- `renksiz_STL/` – print files: `1_govde.stl` … `7_top.stl` (7 parts, each in print orientation, bed at z=0) and `8_stand.stl` (display stand, with a small `OTS` signature at the bottom right of the front face)
- `STEP/8_stand.step` – stand STEP
- `renkli_OBJ/`, `renkli_GLB/` – colour models: `0_altay_tamami` and one file per print part (in assembled position)
- `render_*.png`, `kontrol_*.png` – images (`render_parcalar.png`: exploded view of the parts)
- `altay.blend` – Blender scene
- `altay.py`, `altay_blender.py` – code that generates the model
- `stand_pocket.py`, `stand.py` – stand (`stand_pocket.json`, `stand_olcu.json` are their outputs): the order is in the "Regenerating" section below (text-to-cad, build123d)

## Printing

The model has 7 parts. All print on the face shown, with supports on only for `1_govde` ([BASKI.md](BASKI.md)); the STL files are already in print orientation (bed z=0).

| Part | File | Print orientation | Support |
|---|---|---|---|
| 1 | `1_govde.stl` | flat on its belly (both brackets of the rear basket also reach the bed) | on |
| 2 | `2_yuruyen_aksam_sol.stl` | lying on its hidden inner plate (the face toward the hull) | none |
| 3 | `3_yuruyen_aksam_sag.stl` | same, right side | none |
| 4 | `4_yan_etek_sol.stl` | outer face of the skirt on the bed, the fender shelf rising as an upright wall | none |
| 5 | `5_yan_etek_sag.stl` | same, right side | none |
| 6 | `6_kule.stl` | flat on its base (without the gun) | none |
| 7 | `7_top.stl` | upright on its flat rear face (Ø5.8 mm), muzzle up | none |

- 0.4 mm nozzle and 0.12 mm layers are recommended. The antenna rods are thin (Ø≈0.83 mm at the tip, Ø≈1.1 mm at the base); remove carefully.
- The two brackets at the back of the hull start on the bed with a tiny foot; you can use a brim so they do not come loose in the first layers.
- The gun (7) is 6 cm tall with 21 mm² of bed contact: use a brim.
- The trapezoid-section pin on the turret (6) is a horizontal 3.6 mm overhang; if its underside sags slightly, trim it with a craft knife.
- Each part has 0.3 mm recessed lettering on a hidden face: `GOVDE` (underside of the belly), `KULE` (turret base), `SOL`/`SAG` (on the running gear, inside the idler on the face toward the hull; on the side skirt, the inner edge of the shelf).
- Pins are Ø2.0 mm, holes Ø2.2 mm (0.1 mm clearance); only the rear pin of the running gear is Ø1.6 mm (hole Ø1.8 mm) and its front pin Ø2.4 mm (hole Ø2.6 mm), and holes are 0.4 mm deeper than pins. Apply glue to the pins.
- **Stand:** a flat 170×75×12 mm block, printed on its base; the tank sits in track recesses (0.8 mm deep, 0.3 mm clearance). The lettering on the front face is raised 0.6 mm.
- The barrel of the weapon station (Ø1.25 mm) is on a 45° cradle, its free end is 1.2 mm; there is a 45° band under the AKKOR tubes.
- The only one-ended overhangs flatter than 45° are on the fitting pins (3 mm on the hull, the 3.6 mm trapezoid pin on the turret).
- Surface detail: line width mostly 0.44 mm and up (some edges and tips are thinner and may not print in places), bolt diameter at least 0.46 mm, recesses 0.28 mm, raised detail 0.3-0.42 mm. Print with 0.12 mm layers and keep the primer thin.
- Paint: dark green base, brown and black patches; tracks dark metal/grey, wheel tyres black, optics gloss black.

## Assembly order

1. **Running gear (2, 3):** fit onto the 2 pins on each side wall of the hull. The rear pin is thin (Ø1.6 mm) and 1.5 mm higher, the front pin is thick (Ø2.4 mm); the left unit sits straight only on the left side.
2. **Side skirts (4, 5):** push the 2 pins on each shelf into the holes in the hull wall. The skirt passes over the running gear without touching it.
3. **Turret (6):** the Ø4.5 mm hole in its base goes onto the turret pin on the hull; do not glue it, so the turret can still rotate.
4. **Gun (7):** slide the socket at the back of the barrel onto the trapezoid pin on the mantlet (2.8 mm at the bottom, 0.8 mm at the top, 1.4 mm long, 3.6 mm protrusion; socket 4 mm deep, 0.2 mm clearance on each side) with the wide face down; it fits one way only.

## Regenerating

```
python altay.py .
python stand_pocket.py
cad server start
cad run stand.py
cad model export <id> STEP/8_stand.step
cad model export <id> renksiz_STL/8_stand.stl --tolerance 0.005
blender --background --factory-startup --python altay_blender.py -- .
```
`<id>` is the `id:` line in the output of `cad run stand.py`. `cad run` does not write STL/STEP, export is a separate step; skip `start` if `cad server` is already running.
Requirements: Python 3 + `manifold3d`, `numpy`; Blender 4.2 or later.

## License

- Code (`*.py`): MIT – see `LICENSE`
- Models, images and documents: CC BY 4.0 – see `LICENSE-MODELS`

The name "ALTAY" and the design of the real tank belong to their respective rights holders; this project is unofficial.

---

<a id="turkce"></a>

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

Model 7 parçadır. Hepsi tablaya bastığı yüzde basılır, destek yalnız `1_govde` için açıktır ([BASKI.md](BASKI.md)); STL dosyaları zaten baskı yönündedir (tabla z=0).

| Parça | Dosya | Baskı yönü | Destek |
|---|---|---|---|
| 1 | `1_govde.stl` | karnı üstünde düz (arka sepetin iki konsolu da tablaya iner) | var |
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
