from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    """Состояния регистрации пользователя"""
    waiting_for_city = State()          # Ждём город
    waiting_for_gender = State()        # Ждём выбор своего пола
    waiting_for_looking_for = State()   # Ждём выбор кого ищет
    waiting_for_photo = State()         # Ждём фото
    waiting_for_bio = State()           # Ждём описание (опционально)



class EditProfileStates(StatesGroup):
    waiting_for_choice = State()      # Выбор пункта меню
    waiting_for_city = State()        # Ожидание нового города
    waiting_for_gender = State()      # Ожидание выбора пола
    waiting_for_looking_for = State() # Ожидание выбора кого ищет
    waiting_for_photo = State()       # Ожидание нового фото
    waiting_for_bio = State() 