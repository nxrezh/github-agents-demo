def calculate_discount(price, discount):
    if discount > 0:
        return price - (price * discount / 100)
    
    # Bug: returns None when discount is 0, should return price
