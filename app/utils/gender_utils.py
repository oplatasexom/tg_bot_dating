# Преобразование пола в читаемый текст и обратно
GENDER_TO_TEXT = {
    "male": "Мужской",
    "female": "Женский",
    "other": "Другой"
}

TEXT_TO_GENDER = {
    "Мужской": "male",
    "Женский": "female",
    "Другой": "other"
}

LOOKING_TO_TEXT = {
    "male": "Мужчин",
    "female": "Женщин",
    "other": "Всех"
}

TEXT_TO_LOOKING = {
    "Мужчин": "male",
    "Женщин":"female",
    "Всех": "other"
}

def gender_to_text(gender):
    return GENDER_TO_TEXT.get(gender, "Не указан")

def text_to_gender(text):
    return TEXT_TO_GENDER.get(text)

def looking_to_text(looking):
    return LOOKING_TO_TEXT.get(looking, "Не указано")

def text_to_looking(text):
    return TEXT_TO_LOOKING.get(text)