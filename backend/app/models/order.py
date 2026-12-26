
class Order:
    def __init__(
        self,
        order_id,
        user_id,
        restaurant_id,
        items,
        total_amount,
        status="pending"
    ):
        self.order_id = order_id
        self.user_id = user_id
        self.restaurant_id = restaurant_id
        self.items = items
        self.total_amount = total_amount
        self.status = status

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "restaurant_id": self.restaurant_id,
            "items": self.items,
            "total_amount": self.total_amount,
            "status": self.status
        }
