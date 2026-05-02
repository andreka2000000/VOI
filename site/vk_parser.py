import requests
import re
from datetime import datetime

VK_GROUP_ID = "223118481"  # ID группы из ссылки https://vk.com/public223118481
VK_ACCESS_TOKEN = "vk1.a.jiAUsPr1AXL9jQjeDm4s_iCM2W4gYUcqtJCQiGomJoO7bv4h_SjgvvakWXJwtgen_GTVMbHEcGfyUY8DaIzD6KzZNVp88UtAVawjJMUO4NrNz0NhRPSNfVmi5er6o4u9OLyS48WubrfZrQUez-WLxlTQ1w1SIVQ93E8crgRyzgRl_Fhi6eTrsHj39cuIXLGT3xrtZPiwp93Copx45rd99w"

def clean_text(text, max_chars=280):
    if not text:
        return "Нет текста"
    
    text = re.sub(r'https?://\S+', '', text)
    text = text.replace('\n', ' ').strip()
    
    if len(text) <= max_chars:
        return text
    
    short = text[:max_chars]
    last_dot = short.rfind('.')
    if last_dot > max_chars // 2:
        return short[:last_dot + 1]
    else:
        return short + "..."

def get_news_from_vk(limit=3):  # Сколько новостей показать на сайте
    url = "https://api.vk.com/method/wall.get"
    
    params = {
        "owner_id": -int(VK_GROUP_ID),
        "count": 100,  # Запрашиваем много постов, чтобы добраться до старых
        "v": "5.199"
    }
    
    if VK_ACCESS_TOKEN:
        params["access_token"] = VK_ACCESS_TOKEN
    
    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        if "error" in data:
            print(f"VK API Error: {data['error']}")
            return get_mock_news()
        
        news_list = []
        
        # Проходим по ВСЕМ постам, которые вернул VK
        for item in data["response"]["items"]:
            # Пропускаем закреплённые
            if item.get("is_pinned"):
                continue
            
            # Проверяем, есть ли фото
            has_photo = False
            if "attachments" in item:
                for att in item["attachments"]:
                    if att["type"] == "photo":
                        has_photo = True
                        break
            
            # ЕСЛИ НЕТ ФОТО - ПРОПУСКАЕМ ЭТОТ ПОСТ, НО ПРОДОЛЖАЕМ ИСКАТЬ ДАЛЬШЕ
            if not has_photo:
                continue  # ← ВАЖНО: continue, а НЕ break!
            
            # Если дошли сюда - значит фото есть, берём пост
            full_text = item.get("text", "")
            if not full_text.strip():
                full_text = "Запись в группе ВК"
            
            timestamp = item["date"]
            date_str = datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y")
            short_text = clean_text(full_text)
            
            # Получаем URL фото
            image_url = None
            for att in item["attachments"]:
                if att["type"] == "photo":
                    sizes = att["photo"]["sizes"]
                    if sizes:
                        best = max(sizes, key=lambda x: x.get("width", 0) * x.get("height", 0))
                        image_url = best["url"]
                        break
            
            # Добавляем новость
            news_list.append({
                "id": item["id"],
                "date": date_str,
                "title": short_text[:50] + "..." if len(short_text) > 50 else short_text,
                "text": short_text,
                "image": image_url,
                "vk_url": f"https://vk.com/wall-{VK_GROUP_ID}_{item['id']}"
            })
            
            # Когда набрали нужное количество - останавливаемся
            if len(news_list) >= limit:
                break
        
        print(f"Найдено нормальных постов: {len(news_list)}")  # Отладка
        return news_list
    
    except Exception as e:
        print(f"Ошибка: {e}")
        return get_mock_news()

def get_mock_news():
    return [
        {
            "id": 1,
            "date": "01.05.2026",
            "title": "Проверка подключения",
            "text": "Если вы видите эту новость, значит VK API временно недоступен.",
            "image": None,
            "vk_url": "#"
        }
    ]


