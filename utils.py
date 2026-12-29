import json
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent

def load_json(filename:str)->list:
    file_path=BASE_DIR/"data"/filename
    with open(file_path,"r",encoding="utf-8") as file:
        return json.load(file)
    