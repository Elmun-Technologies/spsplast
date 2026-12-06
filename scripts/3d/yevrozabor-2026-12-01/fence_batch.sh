#!/bin/bash
# Yevrozabor sahnalari (three.js, HDRI bog'), 1500x2120 (A4 yarim bet nisbati 0.707)
cd /home/claude/spsplast
export PW_CHROMIUM_PATH=/opt/pw-browsers/chromium-1254/chrome-linux64/chrome
CAM="ss=1&cx=-2.5&cy=1.05&cz=5.4&tx=1.55&ty=1.3&fov=38&pc=e4ebf5&postc=dfe3e8&edgec=cfd3d8&sunc=fff7ee&env=0.45&sm=2048"
PR=""
while read name p arka; do
  [ -z "$name" ] && continue
  [ -n "$ONLY" ] && [[ " $ONLY " != *" $name "* ]] && continue
  q="$CAM&p=$p$PR"; [ "$arka" = "1" ] && q="$q&arka=1"
  node scripts/3d/sahna/run.mjs fence.html /home/claude/agent/zb/sc3/$name.jpg "$q" 1500 2120 2>&1 | tail -1
done < /home/claude/agent/zb/fence_list.txt
echo DONE
