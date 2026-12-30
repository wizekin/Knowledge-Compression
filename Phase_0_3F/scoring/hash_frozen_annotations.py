from pathlib import Path
import argparse, hashlib, json

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description='Print hashes to record after annotator files are frozen.')
 p.add_argument('--annotator-a',type=Path,required=True); p.add_argument('--annotator-b',type=Path,required=True)
 a=p.parse_args(); print(json.dumps({'annotator_a_file_sha256':sha(a.annotator_a),'annotator_b_file_sha256':sha(a.annotator_b)},indent=2))
if __name__=='__main__': main()
