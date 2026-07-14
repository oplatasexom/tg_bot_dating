import cv2
import numpy as np
from io import BytesIO
from aiogram import Bot

async def create_collage_opencv(bot: Bot, left_file_id: str, right_file_id: str) -> BytesIO:
    # Скачиваем фото
    left_file = await bot.get_file(left_file_id)
    left_bytes = await bot.download_file(left_file.file_path)
    left_image = cv2.imdecode(np.frombuffer(left_bytes.read(), np.uint8), cv2.IMREAD_UNCHANGED)
    
    right_file = await bot.get_file(right_file_id)
    right_bytes = await bot.download_file(right_file.file_path)
    right_image = cv2.imdecode(np.frombuffer(right_bytes.read(), np.uint8), cv2.IMREAD_UNCHANGED)
    
    # Приводим к одинаковой высоте
    target_height = min(left_image.shape[0], right_image.shape[0])
    
    left_ratio = target_height / left_image.shape[0]
    left_width = int(left_image.shape[1] * left_ratio)
    left_image = cv2.resize(left_image, (left_width, target_height), interpolation=cv2.INTER_LANCZOS4)
    
    right_ratio = target_height / right_image.shape[0]
    right_width = int(right_image.shape[1] * right_ratio)
    right_image = cv2.resize(right_image, (right_width, target_height), interpolation=cv2.INTER_LANCZOS4)
    
    # Склеиваем
    collage = np.hstack([left_image, right_image])
    
    # Сохраняем в PNG (без потерь!)
    _, buffer = cv2.imencode('.png', collage)
    output = BytesIO(buffer.tobytes())
    
    return output