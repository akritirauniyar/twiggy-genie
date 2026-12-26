class Dish:
    def __init__(self, dish_id, name, price, category, restaurant_id):
        self.dish_id = dish_id
        self.name = name
        self.price = price
        self.category = category
        self.restaurant_id = restaurant_id
    
    def to_dict(self):
        return {
            "dish_id":
            self.dish_id,
            "name":self.name,
            "price":self.price,
            "category":self.category,
            "restaurant_id":self.restaurant_id

        }   