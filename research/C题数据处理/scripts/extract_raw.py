from pathlib import Path
import json, zipfile, subprocess, shutil, time

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'C_Problem_Data'/'C_Problem_Data'/'Restocking_Problem_and_Data_EN.zip'
OUT=ROOT/'C题数据处理'/'source'
PASSWORD=__import__('os').environ['SHUWEI_DATA_PASSWORD']
OUT.mkdir(parents=True,exist_ok=True)
entries=[]
with zipfile.ZipFile(ARCHIVE) as z:
    for i in z.infolist():
        (OUT/i.filename).resolve().relative_to(OUT.resolve())
        if i.filename.endswith('.zip'): entries.append(i)
for info in entries:
    dest=OUT/info.filename
    if dest.exists() and dest.stat().st_size==info.file_size:
        print('EXISTS',dest.name,flush=True)
        continue
    print('EXTRACT',info.filename,flush=True)
    start=time.time()
    result=subprocess.run(['tar','--passphrase',PASSWORD,'-xf',str(ARCHIVE),'-C',str(OUT),info.filename],capture_output=True,text=True)
    if result.returncode:
        print(result.stderr,flush=True)
        raise RuntimeError('Native extraction failed')
    if dest.stat().st_size!=info.file_size: raise ValueError('File size mismatch')
    print('DONE',dest.name,round(time.time()-start,2),'seconds',flush=True)

for info in entries:
    path=OUT/info.filename
    with zipfile.ZipFile(path) as z:
        inventory=[{'path':i.filename,'bytes':i.file_size,'crc32':f'{i.CRC:08x}','encrypted':bool(i.flag_bits&1)} for i in z.infolist()]
        (ROOT/'C题数据处理'/(path.stem+'_inventory.json')).write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
        print('\nRAW ARCHIVE',path.name,'files',len(inventory),'uncompressed',sum(x['bytes'] for x in inventory),flush=True)
        for x in inventory[:30]: print(x,flush=True)
