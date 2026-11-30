from pathlib import Path
import zipfile,zlib,hashlib,json,csv,time

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'C题数据处理'
INNER=ROOT/'C_Problem_Data/C_Problem_Data/Restocking_Problem_and_Data_EN.zip'
RAW=OUT/'source/Restocking_Problem_and_Data_EN/Raw_Data'

def digest(path):
    crc=0; sha=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(8*1024*1024): crc=zlib.crc32(b,crc); sha.update(b)
    return f'{crc:08x}',sha.hexdigest()

results=[]
with zipfile.ZipFile(ROOT/'C_Problem_Data/C_Problem_Data.zip') as z:
    expected=next(i for i in z.infolist() if i.filename.endswith('.zip'))
    crc,sha=digest(INNER)
    results.append(dict(file=str(INNER.relative_to(ROOT)),bytes=INNER.stat().st_size,crc32=crc,sha256=sha,expected_crc32=f'{expected.CRC:08x}',passed=crc==f'{expected.CRC:08x}' and INNER.stat().st_size==expected.file_size))
    print('INNER',results[-1]['passed'],flush=True)
with zipfile.ZipFile(INNER) as package:
    for path in sorted(RAW.glob('*.zip')):
        expected=next(i for i in package.infolist() if i.filename.endswith('/'+path.name))
        crc,sha=digest(path)
        with zipfile.ZipFile(path) as z:
            bad=z.testzip()
            count=len(z.infolist())
        passed=crc==f'{expected.CRC:08x}' and bad is None and path.stat().st_size==expected.file_size
        results.append(dict(file=str(path.relative_to(ROOT)),bytes=path.stat().st_size,crc32=crc,sha256=sha,expected_crc32=f'{expected.CRC:08x}',all_member_crc_pass=bad is None,first_bad_member=bad,members=count,passed=passed))
        print(path.name,passed,'members',count,flush=True)
(OUT/'integrity.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'archive_manifest_generated.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['file','bytes','sha256','crc32','expected_crc32','passed']); w.writeheader()
    for row in results: w.writerow({k:row[k] for k in w.fieldnames})
assert all(x['passed'] for x in results)
print('ALL ARCHIVES PASS',flush=True)
