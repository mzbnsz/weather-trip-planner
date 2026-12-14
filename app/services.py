def get_clothes_advice(temperature_c: float, wind_km: float):
    if temperature_c < 5:
        advice = "Надень тёплую куртку и шапку."
    elif temperature_c < 15:
        advice = "Надень свитер и лёгкую куртку."
    else:
        advice = "Подойдёт лёгкая одежда."

    if wind_km >= 30:
        advice += " Возьми одежду, которая защищает от ветра."

    return advice


