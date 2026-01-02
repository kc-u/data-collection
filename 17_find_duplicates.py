import os
import imagehash
from PIL import Image

# 設定要檢查的路徑 (可以直接指到 3_starch，或是最上層的 fridge)
# 如果指到 fridge，它會掃描所有子資料夾
target_path = r"C:\Users\TMP-214\Pictures\fridge\93_oyster" 

def find_duplicates(path):
    print(f"正在掃描資料夾: {path} ...\n")
    
    # 用來儲存 {雜湊值: [檔案路徑清單]} 的字典
    hashes = {}
    duplicates = []
    
    # 取得所有圖片檔案
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
    files = [f for f in os.listdir(path) if f.lower().endswith(valid_extensions)]
    files.sort() # 排序，確保我們先處理編號小的

    for filename in files:
        file_path = os.path.join(path, filename)
        
        try:
            with Image.open(file_path) as img:
                # 計算圖片的雜湊值 (使用 average_hash 算法)
                # 這會把圖片縮小並轉灰階算出一個指紋
                img_hash = str(imagehash.average_hash(img))
                
                if img_hash in hashes:
                    # 如果這個指紋已經存在，代表找到重複了
                    original_file = hashes[img_hash]
                    print(f"[發現重複] 圖片 {filename} 與 {original_file} 相同！")
                    duplicates.append((file_path, filename))
                else:
                    # 如果是新指紋，記錄下來
                    hashes[img_hash] = filename
                    
        except Exception as e:
            print(f"無法讀取圖片 {filename}: {e}")

    return duplicates

def delete_files(duplicate_list):
    if not duplicate_list:
        print("\n恭喜！沒有發現重複的圖片。")
        return

    print(f"\n總共發現 {len(duplicate_list)} 張重複圖片。")
    # confirm = input("是否要自動刪除這些重複的圖片 (保留編號較小的)？(y/n): ")
    
    if True:
        for file_path, filename in duplicate_list:
            try:
                os.remove(file_path)
                print(f"已刪除: {filename}")
            except Exception as e:
                print(f"刪除失敗 {filename}: {e}")
        print("清理完成！")
    else:
        print("取消刪除操作。")

if __name__ == "__main__":
    # 執行檢查
    dups = find_duplicates(target_path)
    
    # 執行刪除流程
    delete_files(dups)