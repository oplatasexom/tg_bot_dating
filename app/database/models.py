from sqlalchemy import Column, BigInteger, String, Boolean, DateTime, Integer, ForeignKey, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import enum
from app.database.main_db import Model

class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class User(Model):
    __tablename__ = "users"
    
    tg_id = Column(BigInteger, primary_key=True)#Уникальный ID пользователя в Telegram (главный ключ)
    username = Column(String(255), nullable=True)#@username для связи и упоминаний
    first_name = Column(String(255), nullable=True)#Имя для приветствия
    city = Column(String(255), nullable=True)#Город пользователя — для поиска анкет рядом
    gender = Column(Enum(Gender), nullable=True)#	Пол пользователя (мужчина/женщина/другое)
    looking_for = Column(Enum(Gender), nullable=True)#Кого хочет найти (кого показывать в ленте)
    bio = Column(Text, nullable=True)#Описание профиля ("Люблю котиков и путешествия")
    is_active = Column(Boolean, default=True)#Не забанен ли пользователь
    is_registered = Column(Boolean, default=False)#Прошёл ли полную регистрацию
    created_at = Column(DateTime, server_default=func.now())#Когда зарегистрировался
    updated_at = Column(DateTime, onupdate=func.now())#	Когда последний раз обновлял анкету
    
    ''' При регистрации → создаётся запись
    #При поиске → SELECT * FROM users WHERE city = user.city AND gender = user.looking_for
    #При просмотре профиля → показываем bio, city, gender'''


class Photo(Model):
    __tablename__ = "photos"
    
    id = Column(Integer, primary_key=True)#Уникальный номер фото
    user_tg_id = Column(BigInteger, ForeignKey("users.tg_id", ondelete="CASCADE"))#Кому принадлежит это фото (связь с User)
    file_path = Column(String(500), nullable=False)  # 	Где лежит фото (путь в S3 или file_id в Telegram)
    is_main = Column(Boolean, default=False)#Главное фото (показывается первым в анкете)
    position = Column(Integer, default=0)#Порядок фото (1, 2, 3... для галереи)
    uploaded_at = Column(DateTime, server_default=func.now())#	Когда загрузил


    '''#При регистрации → загружаешь 1 фото → создаётся запись с is_main=True
    #При просмотре анкеты → SELECT * FROM photos WHERE user_tg_id = ? ORDER BY position
    '''




class Swipe(Model):
    __tablename__ = "swipes"
    
    id = Column(Integer, primary_key=True)#Уникальный номер действия
    from_user_id = Column(BigInteger, ForeignKey("users.tg_id", ondelete="CASCADE"))#Кто свайпает (текущий пользователь)
    to_user_id = Column(BigInteger, ForeignKey("users.tg_id", ondelete="CASCADE"))#На кого свайпают (анкета которую оценили)
    action = Column(String(20))  # Что сделал: like (❤️), skip (пропустить), dislike (👎
    viewed_at = Column(DateTime, server_default=func.now())#Когда произошло действие
    is_seen = Column(Boolean, default=False)#Увидел ли второй пользователь этот свайп
    
    '''При нажатии ❤️ → записываем like
        Чтобы не показывать одну анкету дважды: SELECT * FROM swipes WHERE from_user_id = ? AND to_user_id = ?
        При взаимном лайке (оба поставили like друг другу) → создаётся Match
        Важно: Без этой таблицы пользователь будет видеть одни и те же анкеты снова и снова.'''


class Match(Model):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True)#	Уникальный номер мэтча
    user1_id = Column(BigInteger, ForeignKey("users.tg_id", ondelete="CASCADE"))#Первый пользователь
    user2_id = Column(BigInteger, ForeignKey("users.tg_id", ondelete="CASCADE"))#Второй пользователь
    created_at = Column(DateTime, server_default=func.now())#Когда случился мэтч
    is_active = Column(Boolean, default=True)#Активен ли ещё мэтч (не заблокирован)
    telegram_shared = Column(Boolean, default=False)#	Обменялись ли контактами Telegram

    '''Пользователь А ставит ❤️ пользователю Б → записывается Swipe (like)
    Пользователь Б ставит ❤️ пользователю А → видим что уже есть like от А → создаём Match
    Бот отправляет обоим: "У вас взаимная симпатия! Хотите обменяться Telegram?"
    Если оба согласны → telegram_shared = True → отправляем контакты'''

#erd диаграммма https://mermaid.ai/app/projects/242768db-d50f-4d77-811c-aab433825a76/diagrams/88cbd0c5-859f-4e93-a2cc-8d27807b5432/version/v0.1/edit


# ==================== НОВЫЕ МОДЕЛИ ДЛЯ РЕКЛАМЫ ====================

class Ad(Model):
    __tablename__ = "ads"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=True)  # название для админа
    media_type = Column(String(20))  # photo, video, gif, text
    media_file_id = Column(String(500), nullable=True)  # file_id из Telegram
    caption = Column(Text, nullable=True)
    link_url = Column(String(500), nullable=True)
    button_text = Column(String(100), nullable=True)
    weight = Column(Integer, default=1)  # 1-100, чем больше тем чаще
    is_active = Column(Boolean, default=True)
    views = Column(Integer, default=0)  # счётчик показов
    clicks = Column(Integer, default=0)  # счётчик кликов
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class AdImpression(Model):
    __tablename__ = "ad_impressions"
    
    id = Column(Integer, primary_key=True)
    ad_id = Column(Integer, ForeignKey("ads.id", ondelete="CASCADE"))
    user_tg_id = Column(BigInteger, index=True)
    shown_at = Column(DateTime, server_default=func.now())
    clicked = Column(Boolean, default=False)


class AdConfig(Model):
    __tablename__ = "ad_config"
    
    id = Column(Integer, primary_key=True)
    ad_interval = Column(Integer, default=10)  # показывать раз в N анкет
    cooldown_seconds = Column(Integer, default=5)  # нельзя пропустить первые N секунд
    is_enabled = Column(Boolean, default=True)
    updated_at = Column(DateTime, onupdate=func.now())


# ==================== АДМИНЫ ====================

class AdminUser(Model):
    __tablename__ = "admin_users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_super_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())