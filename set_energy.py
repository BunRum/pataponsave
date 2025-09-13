import json
import base64
from pathlib import Path
import sys
import os

# === You need to provide these ===
from pataponsave import SAVE_DIR, backup_saves_with_label, load_and_decrypt, encrypt_data  # Replace with actual function/module

SAVE_FILENAME = "patapon 1+2 replay_savedata_p1.sav"

def modify_energy(value):
    save_path = os.path.join(SAVE_DIR, SAVE_FILENAME)

    if not os.path.exists(save_path):
        print(f"Save file not found at: {save_path}")
        return

    # === DECRYPT ===
    try:
        data = load_and_decrypt(Path(save_path))  # Load and decrypt the save file
    except Exception as e:
        print("Failed to decrypt or parse JSON:", e)
        return

    # === MODIFY data ===
    try:
        data["laboGlobalDatas"][0]["basesData"]["energy"] = value
    except Exception as e:
        print("Failed to modify energy:", e)
        return

    # === ENCRYPT ===
    try:
        encrypted_data = encrypt_data(data)  # Encrypt the modified data
        # new_encrypted_data = encrypt_data(new_json_str)  # ← your own logic
    except Exception as e:
        print("Failed to re-encrypt data:", e)
        return

    # === OVERWRITE FILE ===

    backup_saves_with_label("p1")

    with open(save_path, "wb") as f:
        f.write(encrypted_data)

    print(f"Successfully updated energy to {value} in save file.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python edit_save_energy.py <number>")
        sys.exit(1)

    try:
        energy_value = int(sys.argv[1])
    except ValueError:
        print("Please pass a valid number.")
        sys.exit(1)

    modify_energy(energy_value)
