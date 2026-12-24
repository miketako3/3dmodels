import json
from pathlib import Path

BBL_ROOT = Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
OUT_DIR = Path("/Users/kaito/niji/tools/card-sorter-cad/exports/v2/bambu-presets")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_preset_chain(subdir: str, name: str) -> dict:
    folder = BBL_ROOT / subdir
    chain = []
    seen = set()
    current = name
    while current and current not in seen:
        seen.add(current)
        path = folder / f"{current}.json"
        if not path.exists():
            raise FileNotFoundError(f"Missing preset file: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        chain.append(data)
        current = data.get("inherits")
    merged = {}
    for entry in reversed(chain):
        merged.update(entry)
    merged.pop("inherits", None)
    return merged


machine = load_preset_chain("machine", "Bambu Lab A1 mini 0.4 nozzle")
filament = load_preset_chain("filament", "Bambu PLA Basic @BBL A1M")
process = load_preset_chain("process", "0.20mm Strength @BBL A1M")

process.update(
    {
        "name": "0.20mm Niji Card Rack Strong @BBL A1M",
        "compatible_printers": ["Bambu Lab A1 mini 0.4 nozzle"],
        "layer_height": "0.2",
        "wall_loops": "4",
        "top_shell_layers": "5",
        "bottom_shell_layers": "4",
        "sparse_infill_density": "15%",
        "sparse_infill_pattern": "gyroid",
        "enable_support": "0",
    }
)

(OUT_DIR / "machine.json").write_text(json.dumps(machine, indent=2), encoding="utf-8")
(OUT_DIR / "filament.json").write_text(json.dumps(filament, indent=2), encoding="utf-8")
(OUT_DIR / "process.json").write_text(json.dumps(process, indent=2), encoding="utf-8")

print("Wrote merged official BBL presets to", OUT_DIR)
print("  printer_model:", machine.get("printer_model"))
print("  printable_area:", machine.get("printable_area"))
print("  nozzle_diameter:", machine.get("nozzle_diameter"))
print("  filament_type:", filament.get("filament_type"))
print("  nozzle_temperature:", filament.get("nozzle_temperature"))
print("  textured_plate_temp:", filament.get("textured_plate_temp"))
print("  wall_loops:", process.get("wall_loops"))
print("  top_shell_layers:", process.get("top_shell_layers"))
print("  bottom_shell_layers:", process.get("bottom_shell_layers"))
print("  sparse_infill_density:", process.get("sparse_infill_density"))
print("  sparse_infill_pattern:", process.get("sparse_infill_pattern"))
print("  enable_support:", process.get("enable_support"))
