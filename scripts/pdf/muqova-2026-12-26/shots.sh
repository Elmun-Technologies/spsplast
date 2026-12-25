# nom konsepsiya sahna parametrlar
r(){ python3 mock.py $2 $3 m/$1.png "$4" 2>&1 | grep -E "Error|line|sek"; }
mkdir -p m; X=$1
r A1 A grid "{\"gap\":16,\"sd\":[-1,0.55,0.42],\"sun\":3.0,\"w\":0.34,\"tilt\":0.12,\"rel\":0.7$X}"
r A2 A macro "{\"i\":2,\"rel\":0.7$X}"
r A3 A row "{\"rel\":0.7$X}"
r B1 B grid "{\"gap\":2,\"tilt\":0.10$X}"
r B2 B fan "{\"k\":1$X}"
r C1 C lean "{\"ord\":[2,4,3,1]$X}"
r C2 C grid "{\"gap\":22,\"tilt\":0.12$X}"
r D1 D fan "{\"k\":1$X}"
r D2 D macro "{\"i\":3,\"cam\":[0.27,-0.26,0.17],\"at\":[0.085,-0.045,0.0],\"foc\":[0.10,-0.085,0.01],\"fs\":13$X}"
