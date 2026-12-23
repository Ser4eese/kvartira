#!/bin/zsh
# Готовые рендеры → img/ сайта, картинки Obsidian и превью для мессенджеров.
set -e
cd "${0:h}"; V="/Users/denis/Desktop/projects/Vault/🏠Дом"
put() { magick out/$1.jpg -quality 82 ../img/$2.webp; [[ -n "$3" ]] && sips -s format jpeg -s formatOptions 82 out/$1.jpg --out "$V/Картинки/$3.jpg" >/dev/null; return 0 }
put bedroom-window-evening bed-1 "Спальня 1"; put bedroom-wardrobe-evening bed-2 "Спальня 2"; put bedroom-cinema-evening bed-3 "Спальня 3"
put living-window-evening living-1; put living-kitchen-evening living-2 "Гостиная 2"; put living-cook-evening kitchen "Кухня"
put bedroom-window-day bed-1-day; put living-window-day living-1-day "Гостиная 1"; put living-kitchen-day living-2-day; put living-cook-day kitchen-day
put hall-bench-evening hall-1 "Прихожая 1"; put hall-entry-evening hall-2 "Прихожая 2"
put bath-sink-evening bath-1 "Санузел 1"; put bath-laundry-evening bath-2 "Санузел 2"
magick out/flat-top-day.png -trim +repage -resize 1900x -quality 86 ../img/flat.webp
magick out/flat-top-day.png -trim +repage -background white -flatten "$V/Картинки/План сверху.png"
magick out/living-kitchen-evening.jpg -resize 1200x630^ -gravity center -extent 1200x630 -quality 84 ../img/og.jpg
"$V/Чертежи/export.sh"  # схемы
