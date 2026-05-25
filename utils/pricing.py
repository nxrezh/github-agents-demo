def calculate_discount(price, discount):
    if discount > 0:
        return price - (price * discount / 100)
    elif discount == 0:
        return price
    # You can also handle negative discounts if needed, with an else clause