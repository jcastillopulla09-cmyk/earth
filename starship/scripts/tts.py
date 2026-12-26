"""edge-tts con el certificado del sistema (proxy corporativo). Uso: tts.py voz salida.mp3 "texto" [rate]"""
import sys,asyncio,os,certifi
ca=os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(ca): certifi.where=lambda:ca
import edge_tts,json
async def main(v,out,text,rate="+0%"):
    c=edge_tts.Communicate(text,v,rate=rate,boundary="WordBoundary",proxy=os.environ.get("HTTPS_PROXY"))
    words=[]
    with open(out,"wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary": words.append((ch["offset"]/1e7,ch["duration"]/1e7,ch["text"]))
    json.dump(words,open(out.rsplit(".",1)[0]+".json","w"),ensure_ascii=False)
asyncio.run(main(*sys.argv[1:]))
