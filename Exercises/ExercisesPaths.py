from pathlib import Path

root = Path(__file__).resolve().parent
assets = root / "Assets"
exports = root / "Exports"

print(root)

def getPathToAsset(assetNameWithType) : 
    pathToAsset = assets / assetNameWithType
    if pathToAsset.exists() :
        return str(pathToAsset)
    return ""
     