import json,urllib.request,os
CID='CC-MAIN-2026-51'; URL='https://data.commoncrawl.org/cc-index/collections/CC-MAIN-2026-51/indexes/cluster.idx'; TOTAL=112569965; CHUNK=4194304; CHUNKS=[9, 19]
n=0
with open("CC_SHARD.jsonl","w",encoding="utf-8") as f:
    for ci in CHUNKS:
        s=ci*CHUNK; e=min(s+CHUNK-1,TOTAL-1)
        req=urllib.request.Request(URL,headers={"Range":"bytes=%d-%d"%(s,e),"User-Agent":"quanzhi-v55/1.0"})
        try:
            data=urllib.request.urlopen(req,timeout=60).read()
        except Exception as ex:
            print("ERR",ci,str(ex)[:100]); continue
        for raw in data.split(b"\n"):
            p=raw.decode("utf-8","replace").split()
            if len(p)<5: continue
            surt,ts,shard,off,length=p[:5]
            rec=["commoncrawl_index","web_url",surt+"|"+ts,surt,
                 "https://data.commoncrawl.org/cc-index/collections/%s/indexes/"%CID+shard,
                 "%s %s %s %s"%(ts,shard,off,length),p[5] if len(p)>5 else "","","",
                 json.dumps({"cid":CID,"offset":off,"length":length},ensure_ascii=False)]
            f.write(json.dumps(rec,ensure_ascii=False,separators=(",",":"))+"\n"); n+=1
        print("CHUNK",ci,"ROWS",n,flush=True)
print("SHARD_DONE",n)
