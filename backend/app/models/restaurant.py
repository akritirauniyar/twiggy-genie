class Restaurant:
    def __init__(self, restaurant_id, name,location, rating):
        self.restaurant_id = restaurant_id
        self.name = name
        self.location = location
        self.rating = rating

    def to_dict(self):
        return {
            "restaurant_id":
            self.restaurant_id,
            "name":self.name,
            "location":self.location,
            "rating":self.rating

        }    