import argparse
import sys
import base64
import json
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from pathlib import Path

AES_KEY = b'H2AYuFL!VGW~tQU2'
AES_IV = b'Q4TmjuN,9sFcZjkJ'

DEFAULT_FILES = [
    "patapon 1+2 replay_savedata_p1.sav",
    "patapon 1+2 replay_savedata_p2.sav",
    "patapon 1+2 replay_savedata_system.sav",
]

DEFAULT_FILES_WITH_LABELS = {
    "p1": "patapon 1+2 replay_savedata_p1.sav",
    "p2": "patapon 1+2 replay_savedata_p2.sav",
    "system": "patapon 1+2 replay_savedata_system.sav",
}

SAVE_LABEL_DIRS = {
    "p1": "P1",
    "p2": "P2",
}
SAVE_DIR = r"C:\Users\adamv\AppData\Local\BANDAI NAMCO Entertainment\PATAPON 1+2 REPLAY\Saved\SaveGames\375613849"
def decrypt_aes_cbc_base64(encrypted_b64: str, key: bytes, iv: bytes) -> str:
    encrypted_bytes = base64.b64decode(encrypted_b64)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_bytes = unpad(cipher.decrypt(encrypted_bytes), AES.block_size)
    return decrypted_bytes.decode('utf-8')

def decrypt_aes_cbc_bytes(encrypted_bytes: bytes, key: bytes, iv: bytes) -> str:
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_bytes = unpad(cipher.decrypt(encrypted_bytes), AES.block_size)
    return decrypted_bytes.decode('utf-8')

def encrypt_aes_cbc(data: str, key: bytes, iv: bytes) -> bytes:
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_data = pad(data.encode('utf-8'), AES.block_size)
    return cipher.encrypt(padded_data)

def get_path_with_label(label: str) -> Path:
    if label in SAVE_LABEL_DIRS:
        return Path(SAVE_DIR) / SAVE_LABEL_DIRS[label] / DEFAULT_FILES_WITH_LABELS[label]
    return Path(SAVE_DIR) / DEFAULT_FILES_WITH_LABELS[label]

def get_next_index(prefix: str, ext: str, label: str = "") -> int:
    pattern = f"{prefix}_*_{label}.{ext}" if label else f"{prefix}_*.{ext}"
    existing = sorted(Path(".").glob(pattern))
    indices = []
    for f in existing:
        stem = f.stem
        if label:
            if not stem.endswith(label):
                continue
            stem = stem[:-(len(label) + 1)]
        parts = stem.split("_")
        try:
            idx = int(parts[-1])
            indices.append(idx)
        except ValueError:
            continue
    return max(indices, default=0) + 1

def write_json(label: str, data: dict):
    out_path = Path(f"decrypted_{label}.json")
    with out_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)
    return out_path

def find_single_default_file():
    found_files = [f for f in DEFAULT_FILES if Path(f).exists()]
    if len(found_files) == 1:
        return found_files
    return []

def encrypt_data(data: any, encoding_mode='base64') -> bytes:
    json_str = json.dumps(data, separators=(',', ':'))
    encrypted_bytes = encrypt_aes_cbc(json_str, AES_KEY, AES_IV)
    output_data = base64.b64encode(encrypted_bytes) if encoding_mode == 'base64' else encrypted_bytes
    return output_data

def load_and_decrypt(file_path: Path):
    with file_path.open('rb') as f:
        raw = f.read()

    try:
        raw_text = raw.decode('utf-8')
        return json.loads(decrypt_aes_cbc_base64(raw_text, AES_KEY, AES_IV))
    except (UnicodeDecodeError, ValueError, base64.binascii.Error):
        decrypted = decrypt_aes_cbc_bytes(raw, AES_KEY, AES_IV)
        return json.loads(decrypted)

def backup_saves_with_label(label: str, save_dir: Path = Path(SAVE_DIR)):
    base_name = f"patapon 1+2 replay_savedata_{label}.sav"
    save_path = save_dir.joinpath(SAVE_LABEL_DIRS.get(label)) / base_name
    backup_path = Path("backup") / base_name
    if not save_path.exists():
        print(f"Save file not found at: {save_path}")
        return
    
    with save_path.open('rb') as f:
        data = f.read()
    
    with backup_path.open('wb') as f:
        f.write(data)

    print(f"Backup created: {backup_path}")

def encrypt_and_save_json_file(json_file: Path, encoding_mode='base64', save=False):
    label_candidates = ["p1", "p2", "system"]
    label = next((l for l in label_candidates if l in json_file.name.lower()), json_file.stem)
    backup_saves_with_label(label)
    with json_file.open('r', encoding='utf-8') as f:
        data = json.load(f)

    json_str = json.dumps(data, separators=(',', ':'))
    encrypted_bytes = encrypt_aes_cbc(json_str, AES_KEY, AES_IV)
    output_data = base64.b64encode(encrypted_bytes) if encoding_mode == 'base64' else encrypted_bytes

    # index = get_next_index("patapon 1+2 replay_savedata", "sav", label + "-recrypt")
    base_name = f"patapon 1+2 replay_savedata_{label}.sav"
    # output_dir = SAVE_LABEL_DIRS.get(label, Path("."))
    output_dir = Path("./modified") if save == True else Path(SAVE_DIR) / SAVE_LABEL_DIRS.get(label, "")
    output_path = output_dir / base_name
    bak_path = output_path.with_suffix(output_path.suffix + ".bak")

    with output_path.open('wb') as f:   
        f.write(output_data)

    with bak_path.open('wb') as f:
        f.write(output_data)

    print(f"Encrypted and saved: {output_path}")
    # print(f"Backup created: {bak_path}")



def main(args, pargs):
    print(args)
    if Path(args[0]).suffix == '.json':
        
        encrypt_and_save_json_file(Path(args[0]), encoding_mode='base64', save=pargs.save)
        return

    files_to_load = []
    if len(args) == 1:
        f = Path(args[0])
        if not f.exists():
            print(f"File not found: {f}")
            return
        files_to_load = [str(f)]
    elif len(args) == 3:
        missing = [f for f in args if not Path(f).exists()]
        if missing:
            print(f"Missing files: {missing}")
            return
        files_to_load = list(args)
    elif len(args) == 0:
        single = find_single_default_file()
        if single:
            files_to_load = single
        else:
            existing = [f for f in DEFAULT_FILES if Path(f).exists()]
            if not existing:
                print("No default save files found in current directory.")
                return
            files_to_load = existing
    else:
        print("Invalid number of arguments. Provide either 1, 3, or .json file paths.")
        return

    label_map = {
        "patapon 1+2 replay_savedata_p1.sav": "p1",
        "patapon 1+2 replay_savedata_p2.sav": "p2",
        "patapon 1+2 replay_savedata_system.sav": "system",
    }

    for file_path in files_to_load:
        p = Path(file_path)
        label = label_map.get(p.name, p.stem)
        try:
            data = load_and_decrypt(p)
            json_path = write_json(label, data)
            print(f"decrypted and saved: {json_path}")
        except Exception as e:
            print(f"Error decrypting {file_path}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="*", help="File(s) to process (JSON or .sav)")
    parser.add_argument("--save", action="store_true", help="save to save directory")
    pargs = parser.parse_args()
    main(pargs.files, pargs)
