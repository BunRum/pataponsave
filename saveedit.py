import argparse
from pathlib import Path

from pataponsave import encrypt_data, get_path_with_label, load_and_decrypt, backup_saves_with_label

class SaveEdit:
    def __init__(self):
        print("SaveEdit initialized")
        self.save_path = get_path_with_label("p1")
        self.data = load_and_decrypt(self.save_path)

    def backup_saves(self, label: str):
        backup_saves_with_label(label)
    
    def saveChanges(self):
        self.backup_saves("p1")
        with open(self.save_path, "wb") as f:
            f.write(encrypt_data(self.data))
        print(f"Changes saved to {self.save_path}")

    def set_energy(self, value: int | str):
        baseData = self.data["laboGlobalDatas"][0]["basesData"]
        if isinstance(value, str):
            if value.startswith("+"):
                baseData["energy"] += int(value[1:])
            elif value.startswith("-"):
                baseData["energy"] -= int(value[1:])
            else:
                raise ValueError("Invalid value format. Use +N to increment, -N to decrement, or N to set.")
        else:
            baseData["energy"] = value

    def set_item(self, itemId: int, value: int | str):
        items = self.data["laboGlobalDatas"][0]["gameGlobalData"]["itemGlobalData"]["items"]
        item_index = next((i for i, itemrow in enumerate(items) if itemrow["slotIndex"] == itemId), None)
        item = items[item_index]

        if isinstance(value, str):
            if value.startswith("+"):
                item["num"] += int(value[1:])
            elif value.startswith("-"):
                item["num"] -= int(value[1:])
            else:
                raise ValueError("Invalid value format. Use +N to increment, -N to decrement, or N to set.")
        else:
            item["num"] = value
        print(item)
    


def main(args: argparse.Namespace):
    saveFile = SaveEdit()
    for arg in args.__dict__:
        value = args.__dict__[arg]
        try:
            if arg == "energy":
                saveFile.set_energy(value)
            elif arg == "item":
                saveFile.set_item(value[0], value[1])
        except Exception as e:
            print(f"failed to set {arg} to {value}: {e}")
    saveFile.saveChanges()
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process some files.", argument_default=argparse.SUPPRESS, prog="PROG")
    parser.add_argument("--energy", metavar=("ENERGY"), nargs="?", help="edit energy in save file")
    parser.add_argument("--item", metavar=("ITEM_ID", "VALUE"), nargs=2, help="edit item in save file (use +N to increment, -N to decrement, or N to set)")
    args = parser.parse_args()

    # Convert item value argument to int or increment/decrement
    if hasattr(args, "item"):
        item_id = int(args.item[0])
        value_str = args.item[1]
        if value_str.startswith("+"):
            value = value_str  # Pass as string to handle increment/decrement in set_item
        else:
            value = int(value_str)
        args.item = [item_id, value]
    elif hasattr(args, "energy"):
        if args.energy.startswith("+") or args.energy.startswith("-"):
            args.energy = args.energy
        else:
            args.energy = int(args.energy)

    if not any(vars(args).values()):
        parser.print_help()
        # print("No arguments provided. Exiting.")
    else:
        main(args)