# rpp-profil-banner

<p align="center">
  <img src="./rpp-banner.svg" width="100%" alt="RPP Agency — Google Haritalar SEO, web tasarım, Google Ads ve GEO" />
</p>

[RPP Agency](https://rpp.agency) GitHub profilinde kullanılan animasyonlu SVG banner ve onu üreten Python betiği.

## Ne yapıyor

- **Yazan başlık:** dört hizmet satırı sırayla yazılıp siliniyor (12 saniyelik döngü).
- **Google Haritalar geo-grid'i:** 5×5 sıralama noktası kırmızıdan (20+) yeşile (1–3) dalga halinde dönüyor; işletmenin haritada yükselişini anlatıyor.
- **Sadece SVG + SMIL:** JavaScript yok. GitHub README'de `<img>` olarak çalışır.
- **Gömülü yazı tipleri:** Inter ve JetBrains Mono, kullanılan harflere indirilip dosyanın içine gömülür. Her tarayıcıda aynı görünür.
- **Ölçülmüş genişlikler:** harf genişlikleri gerçek bir Chromium'da ölçülür, imleç harfleri tam takip eder.

## Kendi banner'ını üret

```bash
pip install fonttools brotli playwright
playwright install chromium

mkdir fonts && cd fonts
npm pack @fontsource/inter @fontsource/jetbrains-mono
for f in *.tgz; do mkdir -p "${f%.tgz}" && tar xzf "$f" -C "${f%.tgz}"; done
cd ..

python build_banner.py   # -> rpp-banner.svg
```

Metinleri `build_banner.py` içindeki `LINES`, `PILL`, `SUB` ve `FOOT` değişkenlerinden, grid sıralamalarını `BEFORE` / `AFTER` tablolarından değiştirebilirsin. Renkler rpp.agency'nin paletinden geliyor: `#0A1628`, `#2563EB`, `#10B981`.

## Profil README'sinde kullanım

```html
<img src="./rpp-banner.svg" width="100%" alt="Açıklama" />
```

## Lisans

Kod MIT lisanslıdır. SVG'ye gömülen yazı tipleri ([Inter](https://github.com/rsms/inter), [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)) SIL Open Font License 1.1 ile lisanslıdır.
