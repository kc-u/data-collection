import os

# 設定圖片所在的基礎路徑
base_path = r"C:\Users\TMP-214\Pictures\fridge"

def rename_images():
    # 取得 fridge 下的所有資料夾
    if not os.path.exists(base_path):
        print(f"錯誤：找不到路徑 {base_path}")
        return

    folders = os.listdir(base_path)

    for folder in folders:
        folder_path = os.path.join(base_path, folder)

        # 確保它是一個資料夾
        if not os.path.isdir(folder_path):
            continue

        # 嘗試從資料夾名稱取得編號 (例如 "3_starch" -> 取得 "3")
        try:
            # 以底線分割，取第一個部分
            prefix = folder.split('_')[0]
            
            # 檢查是否為數字 (避免處理到非相關資料夾)
            if not prefix.isdigit():
                continue
                
        except IndexError:
            continue

        print(f"正在處理資料夾：{folder} (編號: {prefix})")

        # 取得該資料夾內的所有圖片檔案
        # 過濾非圖片檔案 (這裡支援常見格式)
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
        files = [f for f in os.listdir(folder_path) if f.lower().endswith(valid_extensions)]

        # 排序檔案，確保 Image_1 在 Image_2 之前 (避免順序亂掉)
        # 這裡使用自然排序邏輯可能比較複雜，簡單的 sort() 通常夠用
        files.sort()

        count = 1
        for old_filename in files:
            # 取得原始副檔名 (例如 .jpg)
            file_name, file_ext = os.path.splitext(old_filename)
            
            # 組合新名稱：編號 + "_" + 兩位數序號 + 副檔名
            # {:02d} 表示如果不滿兩位數，前面補 0 (例如 1 -> 01)
            new_filename = f"{prefix}_{count:02d}{file_ext}"
            
            old_file_path = os.path.join(folder_path, old_filename)
            new_file_path = os.path.join(folder_path, new_filename)

            # 執行重新命名
            # 如果檔名已經正確，就跳過
            if old_filename != new_filename:
                try:
                    os.rename(old_file_path, new_file_path)
                    # print(f"  改名: {old_filename} -> {new_filename}") # 如果不想看太多訊息可以註解掉這行
                except FileExistsError:
                    print(f"  [跳過] 檔案已存在: {new_filename}")
            
            count += 1
            
    print("\n所有圖片重新命名完成！")

if __name__ == "__main__":
    rename_images()