import cv2
import os
import numpy as np
import random
import glob

# ================= 設定區 =================
# 目標資料夾路徑
folder_path = r"C:\Users\TMP-214\Pictures\fridge\93_oyster\images"

# 設定目標數量 (例如想要補滿到 50 張)
target_amount = 70 
# =========================================

def add_noise(image):
    """添加高斯雜訊"""
    row, col, ch = image.shape
    mean = 0
    var = 0.1
    sigma = var ** 0.5
    gauss = np.random.normal(mean, sigma, (row, col, ch))
    gauss = gauss.reshape(row, col, ch)
    noisy = image + gauss * 50 # 50 是雜訊強度係數
    return np.clip(noisy, 0, 255).astype(np.uint8)

def adjust_brightness_contrast(image):
    """隨機調整亮度與對比度"""
    alpha = random.uniform(0.8, 1.2) # 對比度 (0.8 ~ 1.2)
    beta = random.randint(-30, 30)   # 亮度 (-30 ~ 30)
    return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

def blur_image(image):
    """隨機模糊"""
    ksize = random.choice([3, 5]) # 模糊核大小
    return cv2.GaussianBlur(image, (ksize, ksize), 0)

def flip_image(image):
    """水平翻轉"""
    return cv2.flip(image, 1)

def rotate_image(image):
    """隨機微幅旋轉 (-15 到 15 度)"""
    angle = random.randint(-15, 15)
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(image, M, (w, h), borderMode=cv2.BORDER_REFLECT)

def get_next_filename(folder, prefix):
    """找出目前最大的編號，決定下一個檔名"""
    files = glob.glob(os.path.join(folder, f"{prefix}_*.jpg"))
    max_num = 0
    for f in files:
        try:
            # 取得檔名 (例如 9_38.jpg -> 38)
            basename = os.path.basename(f)
            num_part = basename.split('_')[1].split('.')[0]
            num = int(num_part)
            if num > max_num:
                max_num = num
        except:
            continue
    return max_num + 1

def main():
    if not os.path.exists(folder_path):
        print(f"錯誤：找不到資料夾 {folder_path}")
        return

    # 1. 讀取現有圖片
    valid_exts = ['*.jpg', '*.jpeg', '*.png', '*.bmp']
    image_files = []
    for ext in valid_exts:
        image_files.extend(glob.glob(os.path.join(folder_path, ext)))
    
    current_count = len(image_files)
    print(f"目前共有 {current_count} 張圖片。")

    if current_count >= target_amount:
        print(f"數量已達標 ({target_amount} 張)，不需增強。")
        return

    # 2. 取得編號前綴 (例如從 "9_01.jpg" 取得 "9")
    try:
        sample_name = os.path.basename(image_files[0])
        prefix = sample_name.split('_')[0]
    except:
        print("無法識別檔名格式，將使用預設前綴 'aug'")
        prefix = "aug"

    print(f"開始增強圖片... 目標: {target_amount} 張")
    
    next_num = get_next_filename(folder_path, prefix)

    # 3. 開始生成
    while current_count < target_amount:
        # 隨機挑選一張原圖
        src_file = random.choice(image_files)
        img = cv2.imread(src_file)
        
        if img is None:
            continue

        # 隨機挑選一種特效
        effect_choice = random.choice(['noise', 'bright', 'blur', 'flip', 'rotate'])
        
        if effect_choice == 'noise':
            aug_img = add_noise(img)
        elif effect_choice == 'bright':
            aug_img = adjust_brightness_contrast(img)
        elif effect_choice == 'blur':
            aug_img = blur_image(img)
        elif effect_choice == 'flip':
            aug_img = flip_image(img)
        elif effect_choice == 'rotate':
            aug_img = rotate_image(img)
        
        # 儲存圖片
        new_filename = f"{prefix}_{next_num:02d}.jpg"
        save_path = os.path.join(folder_path, new_filename)
        
        cv2.imwrite(save_path, aug_img)
        print(f"已生成: {new_filename} ({effect_choice})")
        
        current_count += 1
        next_num += 1

    print("\n完成！所有圖片已補齊。")

if __name__ == "__main__":
    main()