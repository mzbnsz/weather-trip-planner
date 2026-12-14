def get_clothes_advice(temperature_c: float, wind_km: float):
    # Выбираем одежду по температуре в градусах Цельсия.
    if temperature_c < 5:
        advice = "Надень тёплую куртку и шапку."
    elif temperature_c < 15:
        advice = "Надень свитер и лёгкую куртку."
    else:
        advice = "Подойдёт лёгкая одежда."

    # При ветре от 30 км/ч добавляем совет о защите от ветра.
    if wind_km >= 30:
        advice += " Возьми одежду, которая защищает от ветра."

    return advice