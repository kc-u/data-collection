import json
import re
import jieba

# ==========================================
# 1. 定義替代群組 (Substitution Groups)
# ==========================================
SUBSTITUTION_GROUPS = {
    1:  ("水與高湯", "各式水、高湯基底"),
    2:  ("鹽與鹹味", "鹽、海鹽、岩鹽"),
    3:  ("糖與甜味", "糖、冰糖、砂糖"),
    4:  ("油類", "沙拉油、橄欖油、麻油、香油"),
    5:  ("醬油與調味汁", "醬油、蠔油、魚露"),
    6:  ("酒類", "米酒、紹興酒、白酒"),
    7:  ("醋與酸味", "白醋、烏醋、檸檬汁"),
    8:  ("辛香料(蔥薑蒜)", "蔥、薑、蒜、辣椒、九層塔"),
    9:  ("香料粉", "胡椒粉、五香粉、咖哩粉、義大利香料"),
    10: ("豬肉類", "五花肉、排骨、絞肉、豬肉"),
    11: ("雞肉類", "雞腿、雞胸、全雞、雞翅"),
    12: ("牛肉類", "牛腩、牛腱、肥牛、牛肋"),
    13: ("海鮮魚貝", "魚、蝦、蛤蜊、透抽、魷魚"),
    14: ("葉菜類", "高麗菜、白菜、菠菜、青江菜"),
    15: ("根莖類", "蘿蔔、馬鈴薯、地瓜、南瓜、芋頭"),
    16: ("菇類", "香菇、蘑菇、金針菇、鴻喜菇"),
    17: ("豆類與豆製品", "豆腐、豆乾、豆漿"),
    18: ("蛋類", "雞蛋、鴨蛋"),
    19: ("加工食品", "貢丸、魚丸、火腿、培根、香腸"),
    20: ("澱粉主食", "米、麵、冬粉、年糕"),
    21: ("堅果與乾貨", "花生、紅棗、枸杞、蓮子"),
    22: ("乳製品", "牛奶、奶油、起司、鮮奶油"),
    23: ("瓜果類", "冬瓜、絲瓜、苦瓜、番茄")
}

# ==========================================
# 2. 定義「強力」垃圾詞庫
# ==========================================
# 這些詞只要出現在食材名稱裡，就會被移除
STOP_WORDS = {
    # 廚具與容器
    "電鍋", "鑄鐵鍋", "平底鍋", "炒鍋", "湯鍋", "砂鍋", "悶燒鍋", "燜燒鍋",
    "氣炸鍋", "烤箱", "微波爐", "壓力鍋", "快鍋", "燉鍋", "陶鍋", 
    "大同電鍋", "電子鍋", "果汁機", "調理機", "攪拌棒", "蒸籠", "內鍋", "外鍋",
    "大匙", "小匙", "茶匙", "碗", "杯", "瓶", "罐", "盒", "包", "顆", "粒", "支", "隻",
    
    # 賣場、品牌、行銷用語 (針對你的截圖問題)
    "全聯", "家樂福", "好市多", "COSTCO", "台糖", "大潤發", "頂好",
    "嚴選", "安心", "特選", "頂級", "有機", "新鮮", "生鮮", "手作", "自製",
    "買", "的", "用", "洗淨", "切好", "準備", "處理","可不加", "即", "或", "可省略"
    
    # 無意義的虛詞/動詞/形容詞
    "了", "和", "與", "或", "及", "佐", "將", "把", "去",
    "交給", "使用", "製作", "利用", "省時", "快速", "簡單", "美味", "好吃",
    "超", "很", "非常", "十分", "分鐘", "完成", "上菜", "料理", "食譜",
    "版", "式", "風", "味", "湯品", "家常", "古早味", "私房", "深夜", "食堂",
    "一鍋", "到底", "懶人", "必備", "教", "學", "做", "煮", "燉", "熬",
    "阿基師", "詹姆士", "老師", "媽媽", "阿嬤", "寶寶", "人妻", "廚房",
    
    # 形狀與狀態 (若想保留"肉絲"可將"絲"移除，但建議統一為"肉")
    "切片", "切絲", "切塊", "切丁", "切末", "切段", "去皮", "去骨", "川燙", "汆燙", "泡水",
    "碎", "絲", "片", "塊", "丁", "末", "段", "泥"
}

# ==========================================
# 3. 核心清洗函式
# ==========================================

def filter_chinese_only(text):
    """只保留中文字 (移除英文、數字、符號)"""
    if not text: return ""
    return re.sub(r'[^\u4e00-\u9fa5]', '', text)

def clean_text_with_jieba(text):
    """使用 Jieba 斷詞並過濾"""
    if not text: return ""
    
    # 1. 只留中文
    text_chinese = filter_chinese_only(text)
    
    # 2. 斷詞
    words = jieba.cut(text_chinese, cut_all=False)
    
    # 3. 過濾
    result_words = []
    for w in words:
        if w not in STOP_WORDS:
            result_words.append(w)
    
    return "".join(result_words)

def normalize_ingredient_name(name):
    """
    食材正規化：這是最重要的部分！
    把各種寫法統一成資料庫的標準名稱。
    """
    # 1. 基礎清洗 (移除 "全聯", "買", "切塊" 等)
    clean_name = clean_text_with_jieba(name)
    if not clean_name: return None

    # 2. 強制對照表 (Key = 標準名稱, Value = 各種寫法)
    # 這裡的順序很重要，越長的詞要越早被匹配到
    synonyms = {
        # --- 基本調味 ---
        "水": ["清水", "開水", "熱水", "冷水", "飲用水", "食用水", "高湯", "雞高湯", "素高湯", "湯底"],
        "鹽": ["鹽巴", "海鹽", "食鹽", "岩鹽", "塩"], # 把 塩 轉成 鹽
        "糖": ["砂糖", "細砂糖", "二砂", "冰糖", "椰糖", "黑糖"],
        "醬油": ["生抽", "老抽", "醬油膏", "蔭油"],
        "米酒": ["料理米酒", "清酒", "紹興酒"],
        "油": ["沙拉油", "橄欖油", "香油", "麻油", "葡萄籽油"],
        
        # --- 辛香料 ---
        "蒜頭": ["蒜", "大蒜", "蒜仁", "蒜末", "蒜片", "蒜瓣"],
        "薑": ["老薑", "嫩薑", "薑片", "薑絲", "生薑"],
        "蔥": ["青蔥", "蔥段", "蔥花", "大蔥"],
        "辣椒": ["紅辣椒", "小辣椒", "朝天椒"],
        "胡椒粉": ["白胡椒", "黑胡椒", "胡椒鹽", "胡椒"],

        # --- 肉類 (合併邏輯) ---
        # 如果你想把「豬肉絲」變成「豬肉」，就寫在這裡
        "豬肉": ["豬肉絲", "豬肉片", "豬肉塊", "豬肉丁", "豬絞肉", "絞肉", "五花肉", "梅花肉", "里肌肉", "瘦肉"],
        "排骨": ["豬排骨", "小排", "軟骨", "肋排", "大骨", "龍骨"],
        "雞肉": ["雞腿肉", "雞胸肉", "雞柳", "雞塊"],
        "雞腿": ["大雞腿", "棒棒腿", "去骨雞腿"],
        "牛肉": ["牛腩", "牛腱", "肥牛", "牛肋", "牛肉片", "牛肉塊"],
        
        # --- 海鮮 ---
        "蛤蜊": ["蛤蠣", "文蛤", "花蛤", "蛤仔"],
        "蝦": ["蝦仁", "草蝦", "白蝦", "大蝦"],
        "魚": ["魚片", "魚肉", "鯛魚", "鱸魚", "鮭魚", "虱目魚"],

        # --- 蔬菜 ---
        "番茄": ["蕃茄", "牛番茄", "牛蕃茄", "小番茄", "聖女番茄", "紅番茄"],
        "紅蘿蔔": ["胡蘿蔔", "甘筍"],
        "白蘿蔔": ["蘿蔔", "菜頭"],
        "馬鈴薯": ["洋芋", "薯仔"],
        "雞蛋": ["蛋"],
        "白菜": ["大白菜", "結球白菜", "娃娃菜"],
        "高麗菜": ["椰菜"],
        "花椰菜": ["青花菜", "綠花椰菜", "白花椰菜"],
        "洋蔥": ["白洋蔥", "紫洋蔥"],
        "玉米": ["甜玉米", "水果玉米", "玉米粒"],
        "香菇": ["乾香菇", "鮮香菇", "冬菇"],
        "木耳": ["黑木耳", "白木耳", "雲耳"],
        "豆腐": ["板豆腐", "嫩豆腐", "凍豆腐"],
        "冬粉": ["粉絲"],
        
        # --- 乾貨與加工 ---
        "貢丸": ["香菇貢丸"],
        "菜脯": ["老菜脯", "蘿蔔乾"],
        "紅棗": ["大紅棗"],
        "枸杞": ["枸杞子"]
    }
    
    # 3. 匹配邏輯
    # (A) 完全匹配 (Exact Match)
    for standard, variations in synonyms.items():
        if clean_name in variations or clean_name == standard:
            return standard
            
    # (B) 包含匹配 (Partial Match)
    # 例如: "有機紅蘿蔔" (雖已被Jieba切過，但可能還有殘留) -> "紅蘿蔔"
    # 這裡會檢查：如果 clean_name 包含 "紅蘿蔔"，就回傳 "紅蘿蔔"
    for standard, variations in synonyms.items():
        all_keywords = variations + [standard]
        for keyword in all_keywords:
            if keyword in clean_name:
                return standard

    return clean_name

def classify_ingredient(name):
    """分類食材 (回傳 Category, Group_ID)"""
    if not name: return "其他", None

    # ... (這裡沿用之前的分類邏輯，稍微簡化) ...
    if name == "水": return "水類", 1
    if name in ["鹽", "糖", "醬油", "醋", "油", "米酒", "胡椒粉"]: return "調味料", 2 # 簡化歸類
    if name in ["蔥", "薑", "蒜", "辣椒", "九層塔", "香菜"]: return "辛香料", 8
    if name in ["豬肉", "排骨", "牛肉", "雞肉", "雞腿"]: return "肉類", 10
    if name in ["魚", "蝦", "蛤蜊", "魷魚"]: return "海鮮", 13
    if name in ["白菜", "高麗菜", "花椰菜", "洋蔥", "番茄", "紅蘿蔔", "白蘿蔔", "馬鈴薯", "南瓜", "芋頭", "苦瓜", "絲瓜", "冬瓜"]: return "蔬菜", 14
    if name in ["香菇", "木耳", "金針菇", "杏鮑菇"]: return "菇類", 16
    if name in ["豆腐", "豆乾", "豆漿"]: return "豆類", 17
    if name in ["雞蛋"]: return "蛋類", 18
    if name in ["貢丸", "魚丸", "香腸", "培根", "火腿"]: return "加工食品", 19
    if name in ["米", "麵", "冬粉", "年糕"]: return "主食", 20
    
    return "其他", None

def escape_sql(text):
    if not text: return ""
    return text.replace("'", "''").replace("\\", "\\\\")

def clean_image(url):
    if not url or url.startswith("data:image"): return "NULL"
    return f"'{url}'"

# ==========================================
# 4. 主程式
# ==========================================
try:
    with open('web_crawler/recipes_data/icook_category_8_1006s.json', 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    sql_statements = []
    
    # 插入 Substitution Groups
    sql_statements.append("-- 1. 插入替代群組")
    for gid, (name, desc) in SUBSTITUTION_GROUPS.items():
        sql_statements.append(f"INSERT INTO substitution_groups (id, group_name, description) VALUES ({gid}, '{name}', '{desc}');")
    
    ingredient_map = {} 
    ing_id_counter = 1
    recipe_id_counter = 1
    
    sql_recipes = []
    sql_ingredients = []
    sql_materials = []
    
    print("正在執行 V4 強力清洗 (去除賣場名、形狀詞、合併同義詞)...")
    
    for recipe in raw_data:
        steps = recipe.get('steps', [])
        if not steps: continue
        
        # 清理標題
        title = clean_text_with_jieba(recipe.get('title', ''))
        if not title: continue
        
        image_url = clean_image(recipe.get('cover_image', ''))
        steps_text = "\n".join([f"{i+1}. {filter_chinese_only(step.get('content',''))}" for i, step in enumerate(steps)])
        steps_text = escape_sql(steps_text)
        
        sql_recipes.append(
            f"INSERT INTO recipes (id, title, image_url, steps) VALUES ({recipe_id_counter}, '{title}', {image_url}, '{steps_text}');"
        )
        
        raw_ingredients = recipe.get('ingredients', [])
        for item in raw_ingredients:
            raw_name = item.get('name', '')
            amount = escape_sql(item.get('unit', ''))
            
            # ★★★ 關鍵：正規化 (這裡會把 "家樂福嚴選豬肉絲" 變成 "豬肉") ★★★
            clean_name = normalize_ingredient_name(raw_name)
            
            if not clean_name: continue # 如果洗完變空的就跳過
            
            # 新增食材 (如果還沒出現過)
            if clean_name not in ingredient_map:
                category, sub_group_id = classify_ingredient(clean_name)
                sub_id_val = str(sub_group_id) if sub_group_id is not None else "NULL"
                
                sql_ingredients.append(
                    f"INSERT INTO ingredients (id, name, yolo_label, sub_group_id, category) VALUES ({ing_id_counter}, '{clean_name}', NULL, {sub_id_val}, '{category}');"
                )
                ingredient_map[clean_name] = ing_id_counter
                ing_id_counter += 1
            
            current_ing_id = ingredient_map[clean_name]
            _, group_id = classify_ingredient(clean_name)
            
            # 判斷是否為核心食材
            is_essential = 1 if group_id is not None and group_id not in [2, 3, 4, 5, 6, 7, 9] else 0
            
            sql_materials.append(
                f"INSERT INTO recipe_materials (recipe_id, ingredient_id, amount, is_essential) VALUES ({recipe_id_counter}, {current_ing_id}, '{amount}', {is_essential});"
            )

        recipe_id_counter += 1

    final_sql = sql_statements + ["\n-- Recipes"] + sql_recipes + ["\n-- Ingredients"] + sql_ingredients + ["\n-- Recipe Materials"] + sql_materials

    with open('web_crawler/recipes_data/cleaned_insert.sql', 'w', encoding='utf-8') as f:
        f.write("\n".join(final_sql))
        
    print(f"處理完成！共處理 {recipe_id_counter-1} 道食譜。")
    print(f"總共整理出 {len(ingredient_map)} 種食材。")
    print("SQL 檔案已輸出為 'cleaned_insert.sql'")
    
except FileNotFoundError:
    print("找不到檔案 'icook_category_8_1006s.json'")
except Exception as e:
    print(f"發生錯誤: {e}")