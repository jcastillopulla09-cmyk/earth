import hashlib,sys,time,urllib.parse,urllib.request
names=["Starship Super Heavy V3 illustration (2025-11-21).png","Starship SN20 getting a tile inspection.jpg","Starship S20.jpg"]
for n in names:
    f=n.replace(' ','_'); h=hashlib.md5(f.encode()).hexdigest()
    u=f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(f)}"
    try:
        r=urllib.request.Request(u,headers={"User-Agent":"refsearch/1.0"})
        d=urllib.request.urlopen(r,timeout=25).read(); open('refs/'+f,'wb').write(d); print(f,len(d))
    except Exception as e: print(f,e)
    time.sleep(3)
