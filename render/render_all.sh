#!/bin/zsh
# Все картинки и файлы для просмотра. По одному: два рендера сразу не влезают в память видеокарты.
cd "${0:h}"; mkdir -p out; fail=0
for a in "living day both" "living evening both" "bedroom evening both" "bedroom day window" "bath evening both" \
         "hall evening bench" "hall evening entry" "flat day top" \
         "living day none" "bedroom day none" "hall day none" "bath day none" "flat day none"; do
  set -- ${=a}
  blender -b --factory-startup -P $1.py -- $2 $3 ${SAMPLES:-56} ${WIDTH:-2000} > out/$1-$2-$3.log 2>&1
  grep -qE "Traceback|Insufficient" out/$1-$2-$3.log && { echo "ОШИБКА: $a"; fail=1 } || echo "ok: $a"
done
exit $fail
