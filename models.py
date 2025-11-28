# -*- coding: utf-8 -*-
"""
Модуль моделей данных для системы бронирования билетов.
"""

import uuid
from datetime import datetime
from enum import Enum
from custom_exceptions import *

class OrderStatus(Enum):
    RESERVED = "забронирован"
    PAID = "оплачен"
    CANCELLED = "отменен"

class Event:   
    def __init__(self, name: str, date: datetime, venue: str, total_tickets: int, age_restriction: int = 0):
        
        self.name = name
        self.date = date
        self.venue = venue
        self.total_tickets = total_tickets
        self.available_tickets = total_tickets
        self.age_restriction = age_restriction 
        self.id = str(uuid.uuid4())
        self.tickets = []

    def create_tickets(self, price: float, quantity: int) -> list:
        if quantity < 0:
            raise NegativeValueError("Количество билетов не может быть отрицательным.")
        
        if quantity > self.available_tickets:
            raise NotEnoughTicketsError(self.available_tickets, quantity)
        
        new_tickets = []
        for _ in range(quantity):
            ticket = Ticket(self, price)
            self.tickets.append(ticket)
            new_tickets.append(ticket)
        
        return new_tickets

    def reserve_tickets(self, quantity: int) -> bool:
        if quantity < 0:
            raise NegativeValueError("Количество билетов не может быть отрицательным.")
        if quantity > self.available_tickets:
            raise NotEnoughTicketsError(self.available_tickets, quantity)
        
        self.available_tickets -= quantity
        return True

    def cancel_reservation(self, quantity: int) -> None:
        if quantity < 0:
            raise NegativeValueError("Количество билетов не может быть отрицательным.")
        
        self.available_tickets += quantity
        if self.available_tickets > self.total_tickets:
            self.available_tickets = self.total_tickets

    def check_age_restriction(self, user_age: int) -> bool:
        if user_age < self.age_restriction:
            raise AgeRestrictionError(self.age_restriction, user_age)
        return True

    def get_unsold_tickets(self) -> list:
        return [ticket for ticket in self.tickets if not ticket.is_sold]

    def get_age_restriction_info(self) -> str:
        if self.age_restriction == 0:
            return "Без возрастных ограничений"
        elif self.age_restriction == 18:
            return "18+ (для взрослых)"
        elif self.age_restriction == 16:
            return "16+"
        elif self.age_restriction == 12:
            return "12+"
        else:
            return f"{self.age_restriction}+"

    def __str__(self):
        age_info = self.get_age_restriction_info()
        return f"Мероприятие: '{self.name}' ({self.date.strftime('%d.%m.%Y %H:%M')}), {self.venue}, {age_info}"

    def __repr__(self):
        return f"Event(name='{self.name}', date={self.date}, venue='{self.venue}', age_restriction={self.age_restriction})"

class Ticket:
    
    def __init__(self, event: Event, price: float):
        self.event = event
        self.price = price
        self.id = str(uuid.uuid4())
        self.is_sold = False

    def __str__(self):
        status = "продан" if self.is_sold else "доступен"
        age_info = self.event.get_age_restriction_info()
        return f"Билет {self.id} на '{self.event.name}'. Цена: {self.price} руб. ({status}), {age_info}"

    def __repr__(self):
        return f"Ticket(event='{self.event.name}', price={self.price}, is_sold={self.is_sold})"

class User:
    
    def __init__(self, name: str, age: int, initial_balance: float = 0.0):

        if age < 0 or age > 120:
            raise InvalidAgeError(age)
            
        self.name = name
        self.age = age  
        self._balance = initial_balance
        self.orders = []
        self.id = str(uuid.uuid4())

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount: float):
        if amount <= 0:
            raise NegativeValueError("Сумма пополнения должна быть положительной.")
        self._balance += amount

    def charge(self, amount: float) -> bool:
        if amount < 0:
            raise NegativeValueError("Сумма списания не может быть отрицательной.")
        if amount > self._balance:
            raise InsufficientFundsError(self.balance, amount)
        
        self._balance -= amount
        return True

    def add_order(self, order) -> None:
        self.orders.append(order)

    def get_order_history(self) -> list:
        return self.orders

    def __str__(self):
        return f"Пользователь: {self.name} (Возраст: {self.age} лет, Баланс: {self.balance} руб.)"

    def __repr__(self):
        return f"User(name='{self.name}', age={self.age}, balance={self.balance})"

class Order:
    
    def __init__(self, user: User, booking_system=None):

        self.user = user  
        self.tickets = [] 
        self.status = OrderStatus.RESERVED
        self.created_at = datetime.now()
        self.id = str(uuid.uuid4())
        user.add_order(self)
        
        if booking_system and hasattr(booking_system, 'orders'):
            booking_system.orders.append(self)

    def add_ticket(self, ticket: Ticket) -> bool:
        ticket.event.check_age_restriction(self.user.age)
        
        if ticket.is_sold:
            raise TicketAlreadySoldError(f"Билет {ticket.id} уже продан.")
        
        if ticket.event.reserve_tickets(1):
            self.tickets.append(ticket)
            ticket.is_sold = True
            return True
        return False

    def add_tickets(self, tickets: list) -> bool:
        try:
            if tickets:
                tickets[0].event.check_age_restriction(self.user.age)
            
            tickets[0].event.reserve_tickets(len(tickets))
            
            for ticket in tickets:
                if ticket.is_sold:
                    raise TicketAlreadySoldError(f"Билет {ticket.id} уже продан.")
                self.tickets.append(ticket)
                ticket.is_sold = True
            
            return True
        except TicketBookingError:
            self.cancel_order()
            return False

    def get_total_price(self) -> float:
        return sum(ticket.price for ticket in self.tickets)

    def process_payment(self) -> bool:
        if not self.tickets:
            print("Невозможно оплатить пустой заказ.")
            return False

        total = self.get_total_price()
        try:
            self.user.charge(total)
            self.status = OrderStatus.PAID
            print(f"Заказ {self.id} успешно оплачен! Сумма: {total} руб.")
            return True
        except InsufficientFundsError as e:
            print(f"Ошибка оплаты заказа {self.id}: {e}")
            self.cancel_order()
            return False

    def cancel_order(self):
        for ticket in self.tickets:
            ticket.event.cancel_reservation(1)
            ticket.is_sold = False
        self.status = OrderStatus.CANCELLED
        self.tickets.clear()
        print(f"Заказ {self.id} отменен.")

    def get_order_info(self) -> str:
        tickets_info = "\n".join([f"  - {ticket}" for ticket in self.tickets])
        return (f"Заказ {self.id}\n"
                f"Статус: {self.status.value}\n"
                f"Пользователь: {self.user.name} (Возраст: {self.user.age} лет)\n"
                f"Дата создания: {self.created_at.strftime('%d.%m.%Y %H:%M')}\n"
                f"Общая сумма: {self.get_total_price()} руб.\n"
                f"Билеты:\n{tickets_info}")

    def __str__(self):
        return f"Заказ {self.id}. Статус: {self.status.value}. Сумма: {self.get_total_price()} руб. Билетов: {len(self.tickets)}"

    def __repr__(self):
        return f"Order(user='{self.user.name}', status={self.status}, total={self.get_total_price()})"