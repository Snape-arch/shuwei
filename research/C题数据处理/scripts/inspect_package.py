from pathlib import Path
import json, zipfile, subprocess, shutil

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'C_Problem_Data'/'C_Problem_Data'/'Restocking_Problem_and_Data_EN.zip'
OUT=ROOT/'C题数据处理'
PASSWORD=__import__('os').environ['SHUWEI_DATA_PASSWORD']
OUT.mkdir(exist_ok=True)
with zipfile.ZipFile(ARCHIVE) as z:
    inventory=[{'path':i.filename,'bytes':i.file_size,'crc32':f'{i.CRC:08x}','encrypted':bool(i.flag_bits&1)} for i in z.infolist()]
    (OUT/'package_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    for info in z.infolist():
        if info.is_dir() or '/Raw_Data/' in info.filename: continue
        dest=(OUT/'metadata'/info.filename).resolve()
        dest.relative_to((OUT/'metadata').resolve())
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(z.read(info,pwd=PASSWORD.encode()))
        if dest.suffix in {'.csv','.json','.md','.txt'}:
            print('\nFILE',info.filename,flush=True)
            print(dest.read_text(encoding='utf-8-sig')[:11000],flush=True)
print('TAR',shutil.which('tar'))
