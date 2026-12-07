import unreal

SRC_MAP = "/Game/TowerDefense/Maps/L_TD_Arena01"
TARGETS = [
    "/Game/TowerDefense/Maps/L_TD_Arena02",
    "/Game/TowerDefense/Maps/L_TD_Arena03",
]

def main():
    if not unreal.EditorAssetLibrary.does_asset_exist(SRC_MAP):
        raise RuntimeError(f"Mapa de origem nao encontrado: {SRC_MAP}")

    for dst in TARGETS:
        if unreal.EditorAssetLibrary.does_asset_exist(dst):
            unreal.log_warning(f"PULADO (ja existe): {dst}")
            continue
        duplicated = unreal.EditorAssetLibrary.duplicate_asset(SRC_MAP, dst)
        if not duplicated:
            raise RuntimeError(f"Falha ao duplicar {SRC_MAP} -> {dst}")
        saved = unreal.EditorAssetLibrary.save_loaded_asset(duplicated, False)
        unreal.log_warning(f"DUPLICADO_COM_SUCESSO: {dst} saved={saved}")

if __name__ == "__main__":
    main()
