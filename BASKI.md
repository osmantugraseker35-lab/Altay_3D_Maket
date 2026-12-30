# FDM baskı ayarları

Her satırdan bir dosya biçimi seçin. PrusaSlicer için 3MF dosyasını açın ve nesne ayarlarını tablodan kontrol edin. STL kullanıyorsanız ayarları elle girin. Adetler ve montaj sırası için [README](README.md) dosyasına bakın.

Deneme profili PrusaSlicer 2.9.8, 0,4 mm uç, ilk katman dahil 0,12 mm katman, %100 ölçek, 3 duvar, 5 alt ve üst katman, %15 dolgu. Her dosya 180 × 180 × 180 mm hacimde ayrı dilimlendi. Destek açık olanlarda eşik 35°, üst temas mesafesi 0,2 mm. Kenarlık değerleri mm cinsindendir.

| STL | 3MF | Kenarlık | Destek | Duvar | Düzenleme |
|---|---|---:|---|---|---|
| [1_govde](renksiz_STL/1_govde.stl) | [3MF](PrusaSlicer/1_govde.3mf) | 5 | Açık | Arachne | İnce detay |
| [2_yuruyen_aksam_sol](renksiz_STL/2_yuruyen_aksam_sol.stl) | [3MF](PrusaSlicer/2_yuruyen_aksam_sol.3mf) | 0 | Kapalı | Arachne | — |
| [3_yuruyen_aksam_sag](renksiz_STL/3_yuruyen_aksam_sag.stl) | [3MF](PrusaSlicer/3_yuruyen_aksam_sag.3mf) | 0 | Kapalı | Arachne | — |
| [4_yan_etek_sol](renksiz_STL/4_yan_etek_sol.stl) | [3MF](PrusaSlicer/4_yan_etek_sol.3mf) | 5 | Kapalı | Arachne | — |
| [5_yan_etek_sag](renksiz_STL/5_yan_etek_sag.stl) | [3MF](PrusaSlicer/5_yan_etek_sag.3mf) | 5 | Kapalı | Arachne | — |
| [6_kule](renksiz_STL/6_kule.stl) | [3MF](PrusaSlicer/6_kule.3mf) | 0 | Kapalı | Arachne | İnce detay |
| [7_top](renksiz_STL/7_top.stl) | [3MF](PrusaSlicer/7_top.3mf) | 5 | Kapalı | Arachne | — |
| [8_stand](renksiz_STL/8_stand.stl) | [3MF](PrusaSlicer/8_stand.3mf) | 0 | Kapalı | Arachne | — |

Kendi yazıcı ve filament profilinizi seçin. Tablaya ortalayıp önizlemede ilk katmanı, destekleri ve geçmeleri kontrol edin. Fiziksel baskı ve montaj denenmedi. Önce küçük bir geçme çifti basın.

Bu ayarlar depodaki hazır baskı dosyaları için geçerlidir. Kaynak betikleri yeniden çalıştırmak STL düzeltmelerini geri alabilir.
