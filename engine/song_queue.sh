#!/bin/bash
cd "$(dirname "$0")"
for sid in vit-con-bap dung-dang-dung-de be-danh-rang rua-tay nong-trai-vui-ve xe-cuu-hoa cau-vong-oi dem-sao an-trai-cay ngu-ngon-nhe; do
  for o in "" "--v"; do
    s=$(date +%s); python3 songs.py $sid $o > out/log_song_${sid}${o}.txt 2>&1; echo "$sid$o exit=$? $(( $(date +%s)-s ))s" >> out/song_queue.log
  done
done
cd out && ffmpeg -v error -y -f concat -safe 0 -i _c2.txt -c copy -movflags +faststart tong-hop-2-be-hat-cung-bap.mp4; cd ..; echo ALLDONE >> out/song_queue.log
