import requests
from bs4 import BeautifulSoup
import json
import time
import random

def get_recipe_details(url):
    """
    進入單一食譜內容頁，抓取標題、主圖、食材、步驟
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 1. 抓取標題
        title_tag = soup.find('h1', id='recipe-name')
        title = title_tag.get_text(strip=True) if title_tag else "無標題"
        
        # 2. 抓取主圖
        cover_img_tag = soup.select_one('.recipe-cover img')
        cover_img = cover_img_tag['src'] if cover_img_tag else ""
        
        # 3. 抓取食材
        ingredients = []
        ingredient_tags = soup.select('.ingredient')
        for ing in ingredient_tags:
            name_tag = ing.select_one('.ingredient-name')
            unit_tag = ing.select_one('.ingredient-unit')
            if name_tag:
                ingredients.append({
                    "name": name_tag.get_text(strip=True),
                    "unit": unit_tag.get_text(strip=True) if unit_tag else ""
                })
            
        # 4. 抓取步驟
        steps = []
        step_tags = soup.select('.recipe-details-step-item')
        for i, step in enumerate(step_tags, 1):
            content_tag = step.select_one('.recipe-step-description-content')
            content = content_tag.get_text(strip=True) if content_tag else ""
            step_img_tag = step.select_one('img')
            step_img = step_img_tag['src'] if step_img_tag else ""
            steps.append({
                "step_number": i,
                "content": content,
                "image": step_img
            })
            
        return {
            "title": title,
            "url": url,
            "cover_image": cover_img,
            "ingredients": ingredients,
            "steps": steps
        }
    except Exception as e:
        print(f"抓取 {url} 失敗: {e}")
        return None

def main():
    base_url = "https://icook.tw"
    category_id = "491"  # 你指定的分類 ID
    all_recipes_data = []
    
    # 修改 1: 將範圍改為 1 ~ 25 (代表爬取 page 1 到 24)
    for page in range(1, 50):
        # 修改 2: 將網址改為分類頁面的格式
        list_url = f"{base_url}/categories/{category_id}?page={page}"
        print(f"\n>>> 正在抓取第 {page} 頁列表: {list_url}")
        
        headers = {'User-Agent': 'Mozilla/5.0'}
        try:
            res = requests.get(list_url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            
            # 抓取該頁面所有的食譜連結 (根據你截圖的 class: browse-recipe-link)
            recipe_links = soup.select('a.browse-recipe-link')
            
            if not recipe_links:
                print("找不到食譜連結，可能已到最後一頁或被封鎖。")
                break

            for idx, a in enumerate(recipe_links, 1):
                recipe_url = base_url + a['href']
                print(f"  ({idx}/{len(recipe_links)}) 爬取詳情: {recipe_url}")
                
                recipe_info = get_recipe_details(recipe_url)
                if recipe_info:
                    all_recipes_data.append(recipe_info)
                
                # 安全延遲：爬 24 頁量很大，建議隨機休息 1~2 秒，避免 IP 被鎖
                time.sleep(random.uniform(1, 2))
                
        except Exception as e:
            print(f"分頁 {page} 發生錯誤: {e}")
            continue

    # 存檔
    with open(f'icook_category_{category_id}_{len(all_recipes_data)}s.json', 'w', encoding='utf-8') as f:
        json.dump(all_recipes_data, f, ensure_ascii=False, indent=4)
    
    print(f"\n完成！總共抓取 {len(all_recipes_data)} 條食譜。")

if __name__ == "__main__":
    main()