
from datetime import datetime, timedelta

def estimate_date_multi(user_id):
    checkpoints = [
        (1, datetime(2013, 8, 1)),
        (10_000_000, datetime(2014, 3, 1)),
        (50_000_000, datetime(2014, 10, 1)),
        (100_000_000, datetime(2015, 1, 1)),
        (150_000_000, datetime(2015, 6, 1)),
        (200_000_000, datetime(2015, 10, 1)),
        (300_000_000, datetime(2016, 6, 1)),
        (400_000_000, datetime(2016, 12, 1)),
        (500_000_000, datetime(2017, 5, 1)),
        (650_000_000, datetime(2017, 10, 1)),
        (800_000_000, datetime(2018, 3, 1)),
        (1_000_000_000, datetime(2018, 10, 1)),
        (1_200_000_000, datetime(2019, 3, 1)),
        (1_500_000_000, datetime(2020, 4, 1)),
        (1_800_000_000, datetime(2020, 9, 1)),
        (2_000_000_000, datetime(2021, 1, 1)),
        (2_500_000_000, datetime(2021, 6, 1)),
        (3_000_000_000, datetime(2021, 11, 1)),
        (3_500_000_000, datetime(2022, 2, 1)),
        (4_000_000_000, datetime(2022, 6, 1)),
        (4_500_000_000, datetime(2022, 10, 1)),
        (5_000_000_000, datetime(2023, 2, 1)),
        (5_500_000_000, datetime(2023, 6, 1)),
        (6_000_000_000, datetime(2023, 9, 1)),
        (6_500_000_000, datetime(2023, 12, 1)),
        (7_000_000_000, datetime(2024, 4, 1)),
        (7_500_000_000, datetime(2024, 7, 1)),
        (8_000_000_000, datetime(2024, 10, 1)),
        (8_500_000_000, datetime(2025, 1, 1)),
        (9_000_000_000, datetime(2025, 4, 1)),
    ]

    if user_id < 1:
        return None, None, None

    prev_id, prev_date = checkpoints[0]
    next_id, next_date = checkpoints[-1]

    for i in range(len(checkpoints) - 1):
        if checkpoints[i][0] <= user_id <= checkpoints[i+1][0]:
            prev_id, prev_date = checkpoints[i]
            next_id, next_date = checkpoints[i+1]
            break

    if user_id > checkpoints[-1][0]:
        delta_days = (next_date - prev_date).days
        delta_ids = next_id - prev_id
        estimated_days = int((user_id - next_id) * (delta_days / delta_ids))
        estimated = next_date + timedelta(days=estimated_days)
    else:
        ratio = (user_id - prev_id) / (next_id - prev_id)
        delta_days = (next_date - prev_date).days
        estimated = prev_date + timedelta(days=int(delta_days * ratio))

    # Погрешность: старые ID точнее, новые — размытее
    error_days = 60 if user_id > 5_000_000_000 else 30
    date_min = estimated - timedelta(days=error_days)
    date_max = estimated + timedelta(days=error_days)

    return estimated, date_min, date_max

def get_generation(user_id):
    if user_id < 100_000_000:
        return "Древний (2013-2014)"
    elif user_id < 500_000_000:
        return "Старый (2015-2017)"
    elif user_id < 1_500_000_000:
        return "Средний (2018-2019)"
    elif user_id < 3_000_000_000:
        return "Новый (2020-2021)"
    elif user_id < 6_000_000_000:
        return "Свежий (2022-2023)"
    else:
        return "Совсем новый (2024+)"

def main():
    print("=== Оценка даты регистрации Telegram ===")
    while True:
        user_input = input("Введи ID: ").strip()
        if not user_input.isdigit():
            print("Ошибка: ID должен состоять только из цифр. Попробуй снова.\n")
            continue

        user_id = int(user_input)
        if user_id < 1:
            print("Ошибка: ID должен быть больше нуля. Попробуй снова.\n")
            continue

        estimated, d_min, d_max = estimate_date_multi(user_id)
        
        print("\n" + "="*40)
        print(f"ID: {user_id}")
        print(f"Примерная дата регистрации: {estimated.strftime('%d.%m.%Y')}")
        print(f"Диапазон: {d_min.strftime('%d.%m.%Y')} — {d_max.strftime('%d.%m.%Y')}")
        print(f"Поколение: {get_generation(user_id)}")
        
        # Сколько лет назад
        now = datetime.now()
        years_ago = (now - estimated).days / 365.25
        print(f"Возраст аккаунта: ~{years_ago:.1f} лет")
        print("="*40)
        print()
        break

if __name__ == "__main__":
    main()
