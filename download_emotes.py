import os
import re
import requests
from concurrent.futures import ThreadPoolExecutor

# 保存目录
SAVE_DIR = "lol_emotes"
os.makedirs(SAVE_DIR, exist_ok=True)

# 官方最新中文表情元数据（实时同步客户端最新版本）
JSON_URL = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/zh_cn/v1/summoner-emotes.json"
ASSET_BASE = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default/"

session = requests.Session()

def clean_name(name):
    return re.sub(r'[\\/:*?"<>|]', '_', name).strip()

def download_one(item):
    icon_path = item.get("inventoryIcon", "")
    if not icon_path:
        return

    # CommunityDragon 路径必须全小写
    rel_path = icon_path.replace("/lol-game-data/assets/", "").lower()
    url = ASSET_BASE + rel_path

    emote_id = item.get("id", "0")
    name = clean_name(item.get("name", "")) or "未命名"
    # 用“中文名_ID.png”防止重名覆盖
    filepath = os.path.join(SAVE_DIR, f"{name}_{emote_id}.png")

    if os.path.exists(filepath):
        return  # 已存在则跳过，支持断点续传

    try:
        r = session.get(url, timeout=15)
        if r.status_code == 200:
            with open(filepath, "wb") as f:
                f.write(r.content)
            print(f"[成功] {name}_{emote_id}.png")
    except Exception as e:
        print(f"[失败] {name}_{emote_id}: {e}")

def main():
    print("正在获取最新表情列表...")
    data = session.get(JSON_URL, timeout=20).json()
    print(f"共找到 {len(data)} 条记录，开始多线程下载...")

    # 开 16 个线程同时下，速度比较快
    with ThreadPoolExecutor(max_workers=16) as executor:
        executor.map(download_one, data)
    print("全部搞定！")

if __name__ == "__main__":
    main()