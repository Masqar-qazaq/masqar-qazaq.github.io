#!/bin/bash
# скачать ролики по списку, сжать для сайта, снять с каждого заставку
set -u
mkdir -p src tarih; bad=0
while read -r id url; do
  [ -n "$id" ] || continue
  if ! curl -fsSL --retry 4 --retry-delay 3 -m 180 -o "src/$id.mp4" "$url"; then echo "НЕ СКАЧАЛСЯ $id"; bad=$((bad+1)); continue; fi
  ffmpeg -v error -y -i "src/$id.mp4" -an -map_metadata -1 -vf "crop=iw:trunc(iw*3/8)*2,scale=960:720:flags=lanczos,hqdn3d=1.2:1.0:3:3,format=yuv420p" -r 24 -c:v libx264 -preset veryslow -tune film -crf 24 -maxrate 2400k -bufsize 4800k -profile:v high -level 4.0 -g 48 -movflags +faststart "tarih/$id.mp4" </dev/null || { echo "НЕ СЖАЛСЯ $id"; bad=$((bad+1)); }
  ffmpeg -v error -y -ss 0.4 -i "src/$id.mp4" -frames:v 1 -vf "crop=iw:trunc(iw*3/8)*2,scale=960:720:flags=lanczos" -q:v 5 "tarih/$id.jpg" </dev/null
  if [ "$id" = 11b ]; then mkdir -p kino/best; ffmpeg -v error -y -i "src/$id.mp4" -an -c:v libx264 -preset slow -crf 13 -pix_fmt yuv420p "kino/best/$id.mp4" </dev/null; fi # этот дорисовываю сам
  ls -l "src/$id.mp4" "tarih/$id.mp4" | awk '{printf "%s %s  ",$5,$9}'; echo
done < kino/list.txt
echo "ошибок: $bad"; du -sh tarih; exit $((bad>0))
# ещё раз, с хорошей копией
