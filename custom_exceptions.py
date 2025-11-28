class TicketBookingError(Exception):
    pass

class NotEnoughTicketsError(TicketBookingError):
    def __init__(self, available, requested):
        self.available = available
        self.requested = requested
        super().__init__(f"Запрошено {requested} билетов, доступно {available}.")

class InsufficientFundsError(TicketBookingError):
    def __init__(self, balance, total):
        self.balance = balance
        self.total = total
        super().__init__(f"Недостаточно средств. Баланс: {balance}, требуется: {total}.")

class NegativeValueError(TicketBookingError):
    pass

class TicketAlreadySoldError(TicketBookingError):
    pass

class AgeRestrictionError(TicketBookingError):
    def __init__(self, required_age, user_age):
        self.required_age = required_age
        self.user_age = user_age
        super().__init__(f"Мероприятие доступно с {required_age} лет. Ваш возраст: {user_age} лет.")

class InvalidAgeError(TicketBookingError):
    def __init__(self, age):
        self.age = age
        super().__init__(f"Некорректный возраст: {age}. Возраст должен быть от 0 до 120 лет.")