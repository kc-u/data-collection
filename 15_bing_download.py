from bing_image_downloader import downloader
import os

# 設定基礎路徑
base_path = r"C:\Users\TMP-214\Pictures\fridge"

# 定義搜尋關鍵字與資料夾名稱的對應
# 建議關鍵字加上 'packaging' 或 'food' 以提高精準度
search_dict = {
    # "3_starch": "澱粉",       # 澱粉建議找包裝，不然只是一堆白粉
    # "9_pepper": "胡椒粉",    # 胡椒粉找罐子
    # "15_carrot": "carrot",
    # "21_fish": "whole raw fish",
    # "27_potato": "potato vegetable",
    # "33_goji_berry": "dried goji berry",
    # "39_chili_sauce": "辣椒醬",
    # "45_five_spice_powder": "five spice powder packaging",
    '1':'蛤蠣'
    # "51_sesame": "sesame seeds black and white",
    # "57_cheese": "cheese slice block",
    # "63_sweet_potato": "sweet potato raw",
    # "69_bitter_melon": "bitter melon raw",
    # "75_lemon": "lemon fruit",
    # "81_lotus_seed": "dried lotus seed",
    # "87_powder": "flour powder pile",             # '粉'這個定義很模糊，建議確認是用途
    # "93_oyster": "raw oyster meat",
    # "99_fermented_bean_curd": "fermented bean curd jar" # 豆腐乳找罐裝
}

def download_images():
    for folder_name, query in search_dict.items():
        output_dir = os.path.join(base_path, folder_name)
        
        print(f"正在下載: {query} -> {folder_name}")
        
        try:
            downloader.download(
                query, 
                limit=55,  # 下載 55 張，預留 5 張刪除壞圖
                output_dir=base_path, # 注意：庫會自動建立子資料夾，這裡指向父目錄即可，但庫預設用 query 當資料夾名
                adult_filter_off=True, 
                force_replace=False, 
                timeout=10, 
                verbose=False
            )
            
            # 因為 bing downloader 會用 query 當資料夾名，我們需要手動改名或移動
            # 這裡為了簡單，建議下載後手動整理，或者修改腳本進行 rename
            # 但最簡單的方法是：下載後把 bing 產生的資料夾內容移到您建立的編號資料夾中
            
        except Exception as e:
            print(f"下載失敗 {folder_name}: {e}")

if __name__ == "__main__":
    download_images()