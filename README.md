# HÜRKUŞ-II 3D baskı maketi

TUSAŞ HÜRKUŞ-II eğitim uçağının 1:72 ölçekli durağan sergi maketi. Resmî ürün değildir, hobi amaçlı çizilmiştir. Yalnız dış görünüşü gösterir. Henüz basılıp denenmedi.

Boyama 28 Eylül 2026'da teslim edilen 26-06 numaralı uçağa göredir.

![genel](render_34_on.png)
![stand](render_stand.png)
![burun](render_yakin_1.png)
![kuyruk](render_yakin_2.png)

## Ayrıntılar

Baskıda çıkanlar (STL):

- Gövde, kanat, yatay ve dikey kuyrukta panel çizgileri ve perçin sıraları (perçin çukuru 0,56 mm)
- Servis kapakları, motor kaportasının üst ayrım çizgileri, menteşe yerleri ve havalandırma yarıkları
- Flap, kanatçık, irtifa ve istikamet dümeni ayrımları, menteşe yuvaları, trim parçaları
- Kanopi alt çerçevesi ve ortadaki tek kemer, sırt anteni, burun üstü ışığı, sol kanatta pitot
- İniş takımında makas, kapak, jant delikleri, lastik izi; pervane göbeğinde halka; açık egzoz ağızları

Yalnız renkli dosyalarda (OBJ/GLB):

- Köpek balığı ağzı, göz, kuyrukta akrep arması, sol yanda "K. Atatürk" imzası, numaralar, bayrak, kokart, uyarı üçgenleri, beyaz sırt anteni
- Metal ön kenarlar, koyu egzoz içi, küçük etiket plakaları, kanat ucu seyir ışıkları
- Cam üzerinde koltuk ve gösterge paneli gölgeleri (cam dolu olduğu için içeri konamadı)

## Ölçü

Açıklık 138 mm, boy 153 mm (spinner ucundan kuyruk ucuna; 11,17 m 1:72'de 155 mm eder, maketin kuyruğu 2 mm kısa). Stand tabanı 92 x 58 x 8,5 mm, tabanla birlikte toplam yükseklik yaklaşık 59 mm. Uçak tabanda yatay, üç tekeri üstünde durur.

## Parçalar

| Dosya (renksiz_STL) | Parça | Tablaya gelen yüz |
|---|---|---|
| 1_govde_sol | sol gövde yarısı | kesim yüzü |
| 2_govde_sag | sağ gövde yarısı | kesim yüzü |
| 3_govde_kamalari | iki hizalama kaması (tek dosyada iki cisim) | düz yüz |
| 4_kanat_sol | sol kanat | alt yüz |
| 5_kanat_sag | sağ kanat | alt yüz |
| 6_yatay_kuyruk | yatay kuyruk | alt yüz |
| 7_pervane | 5 palalı pervane | göbek arkası |
| 8_burun_takimi | burun iniş takımı | yan yüz |
| 9_ana_takim_sol, 10_ana_takim_sag | ana iniş takımları | dış yüz |
| 11_stand_tabani | tekerlek yuvalı taban | alt yüz |

Parçalar STL içinde baskı yönünde durur, döndürmeyin.

## Baskı

- FDM, 0,4 mm nozül, 0,12 mm katman, 3 duvar, %15 dolgu, destek yok.
- En ince ayrıntılar 0,4 ile 0,6 mm arasında (çizgiler, karın anteni, firar kenarı, pala ucu). Çizgi ve perçinler için 0,12 mm katman ve ince duvar algılama açık olsun. Bu kısımlarda dış duvarı yavaş basın (20-25 mm/s).
- İnce parçalarda (pervane, iniş takımları) kenar eteği (brim) kullanın.
- Soket tavanlarında en çok 6 mm'lik kısa köprüler vardır.

## Montaj

Geçmeler 0,13 mm boşlukla çizildi. Yazıcınızda sıkı gelirse pimi hafifçe zımparalayın.

1. Sol gövde yarısına iki kamayı takın: önde D kesitli, arkada köşesi pahlı kare.
2. Sağ yarıyı kapatın.
3. Yatay kuyruğu arkadan yuvaya sürün; üstündeki feder yukarı bakar.
4. Kanat dillerini gövde yanındaki yuvalara itin. Pahlı köşe üst önde kalır.
5. Pervaneyi burundaki D mile takın ve bir damla yapıştırıcı sürün, yoksa düşer.
6. Burun takımını gövde altına, ana takımları kanat altlarına takın; üç pime de yapıştırıcı sürün. Sol ve sağ pimlerin ölçüsü farklıdır.
7. Tabandaki üç yuvaya (1,2 mm derin, her yanda 0,13 mm boşluk) birer damla yapıştırıcı koyup tekerleri oturtun.

**Tekerleri ve iniş takımı pimlerini yapıştırmadan bırakmayın.** Basılı maketin ağırlık merkezi ana tekerlerin yaklaşık 14 mm gerisinde kalır. Burun tekeri yuvaya, burun pimi de gövdeye yapıştırılmalıdır; pim yuvadan çıkarsa uçak kuyruğunun üstüne oturur.

![parçalar](render_parcalar.png)
![geçmeler](render_montaj.png)

## Belirsizlikler

- Boy, açıklık ve yükseklik HÜRKUŞ-1 değerleridir; HÜRKUŞ-II için ayrı resmî ölçü bulunamadı.
- Gövde kesitleri, panel çizgileri ve boya desenleri fotoğraflardan göz kararı oranlandı. Köpek balığı ağzı, göz, akrep arması ve imza sadeleştirilmiş çizimlerdir. İmza yalnız sol yanda fotoğraftan görüldüğü için sağ yana konmadı.
- Perçin sıralarının, servis kapaklarının ve kaporta çizgilerinin yerleri temsilidir; fotoğraflarda tek tek okunmuyor.
- Kanat ucu seyir ışıklarının yeri ve rengi genel havacılık düzenine göredir.
- Sarı, mavi ve siyah boyalı prototiplerden yalnız şekil alındı.
- Küçük uyarı yazıları okunmadığı için eklenmedi. Burnun önündeki parlak metal kısım yapılmadı.
- "K. Atatürk" imzasının çizgileri ve akrebin bacakları baskıda çıkmayacak kadar ince; yalnız renkli dosyalarda vardır.
- Statik boşaltıcılar ve tel antenler basılamayacak kadar ince olduğu için yok.

## Kaynaklar

Envantere giriş: ilk iki HÜRKUŞ-II 28 Eylül 2026'da Türk Hava Kuvvetleri'ne teslim edildi.

- https://rayhaber.com/2026/09/hurkus-iinin-ilk-iki-ucagi-turk-hava-kuvvetlerine-teslim-edildi/
- https://thedefensepost.com/2026/09/30/turkey-hurkus-jet-trainers/
- Ölçüler: https://en.wikipedia.org/wiki/TAI_H%C3%BCrku%C5%9F
- Fotoğraflar: https://commons.wikimedia.org (TAI Hürkuş araması)

## Yeniden üretme

    python hurkus.py .
    blender --background --factory-startup --python hurkus_blender.py -- .

Python için `manifold3d` ve `numpy` gerekir. Yazılar Windows'taki Arial Bold'dan alınır.

## Lisans

Kod MIT (LICENSE), modeller ve görseller CC BY 4.0 (LICENSE-MODELS).
