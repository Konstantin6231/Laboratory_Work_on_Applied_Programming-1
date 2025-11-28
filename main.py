from datetime import datetime
from models import Event, User, Order, Ticket
from serializer import BookingSystemSerializer
from custom_exceptions import *

class BookingSystem: 
    def __init__(self):
        self.events = []
        self.users = []
        self.orders = []
    
    def create_sample_data(self):
        try:
            exhibition = Event("Выставка кошек", datetime(2024, 6, 15, 10, 0), "Экспоцентр", 3, 0)  
            club_night = Event("Ночной клуб", datetime(2024, 7, 10, 23, 0), "Клуб 'Атмосфера'", 10, 18) 
            horror_movie = Event("Фильм ужасов", datetime(2024, 10, 31, 20, 0), "Кинотеатр 'Синема'", 8, 16) 
            
            exhibition.create_tickets(300, 3)
            club_night.create_tickets(800, 10)
            horror_movie.create_tickets(400, 8)
            
            user1 = User("Иван Петров", 25, 2000)  
            user2 = User("Мария Сидорова", 30, 1500)  
            user3 = User("Алексей Иванов", 16, 1000)  
            user4 = User("Елена Козлова", 14, 500)  
            
            self.events.extend([exhibition, club_night, horror_movie])
            self.users.extend([user1, user2, user3, user4])
            
            print("Тестовые данные созданы успешно!")
            
        except TicketBookingError as e:
            print(f"Ошибка при создании тестовых данных: {e}")

    def create_event_interactive(self):
        print("\n" + "="*50)
        print("СОЗДАНИЕ НОВОГО МЕРОПРИЯТИЯ")
        print("="*50)
        
        try:
            name = input("Введите название мероприятия: ").strip()
            if not name:
                print("Название не может быть пустым!")
                return
            
            date_str = input("Введите дату и время (формат: ГГГГ-ММ-ДД ЧЧ:ММ): ").strip()
            try:
                event_date = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
                if event_date < datetime.now():
                    print("Дата мероприятия не может быть в прошлом!")
                    return
            except ValueError:
                print("Неверный формат даты! Используйте: ГГГГ-ММ-ДД ЧЧ:ММ")
                return
            
            venue = input("Введите место проведения: ").strip()
            if not venue:
                print("Место проведения не может быть пустым!")
                return
            
            try:
                total_tickets = int(input("Введите общее количество билетов: ").strip())
                if total_tickets <= 0:
                    print("Количество билетов должно быть положительным!")
                    return
            except ValueError:
                print("Неверный формат количества билетов!")
                return
            
            print("\nВыберите возрастное ограничение:")
            print("Без ограничений")
            print("6+")
            print("12+")
            print("16+") 
            print("18+")
            
            try:
                age_restriction = int(input("Введите возрастное ограничение (0-18): ").strip())
                if age_restriction not in [0, 6, 12, 16, 18]:
                    print("Неверное возрастное ограничение! Установлено: без ограничений")
                    age_restriction = 0
            except ValueError:
                print("Неверный формат! Установлено: без ограничений")
                age_restriction = 0
            
            try:
                ticket_price = float(input("Введите цену билета: ").strip())
                if ticket_price <= 0:
                    print("Цена билета должна быть положительной!")
                    return
            except ValueError:
                print("Неверный формат цены!")
                return
            
            new_event = Event(name, event_date, venue, total_tickets, age_restriction)
            new_event.create_tickets(ticket_price, total_tickets)
            self.events.append(new_event)
            
            print(f"\n Мероприятие успешно создано!")
            print(f"   Название: {new_event.name}")
            print(f"   Дата: {new_event.date.strftime('%d.%m.%Y %H:%M')}")
            print(f"   Место: {new_event.venue}")
            print(f"   Билетов: {new_event.total_tickets}")
            print(f"   Возрастное ограничение: {new_event.get_age_restriction_info()}")
            print(f"   Цена билета: {ticket_price} руб.")
            
        except TicketBookingError as e:
            print(f" Ошибка при создании мероприятия: {e}")
        except Exception as e:
            print(f" Неизвестная ошибка: {e}")

    def create_user_interactive(self):
        print("\n" + "="*50)
        print("СОЗДАНИЕ НОВОГО ПОЛЬЗОВАТЕЛЯ")
        print("="*50)
        
        try:
            name = input("Введите имя пользователя: ").strip()
            if not name:
                print("Имя не может быть пустым!")
                return
            
            existing_names = [user.name for user in self.users]
            if name in existing_names:
                print(f"Пользователь с именем '{name}' уже существует!")
                return
            
            try:
                age = int(input("Введите возраст пользователя: ").strip())
                if age < 0 or age > 120:
                    print("Возраст должен быть от 0 до 120 лет!")
                    return
            except ValueError:
                print("Неверный формат возраста!")
                return
            
            balance_str = input("Введите начальный баланс (по умолчанию 0): ").strip()
            if balance_str:
                try:
                    balance = float(balance_str)
                    if balance < 0:
                        print("Баланс не может быть отрицательным! Установлен 0.")
                        balance = 0.0
                except ValueError:
                    print("Неверный формат баланса! Установлен 0.")
                    balance = 0.0
            else:
                balance = 0.0
            
            new_user = User(name, age, balance)
            self.users.append(new_user)
            
            print(f"\n Пользователь успешно создан!")
            print(f"   Имя: {new_user.name}")
            print(f"   Возраст: {new_user.age} лет")
            print(f"   Баланс: {new_user.balance} руб.")
            
        except InvalidAgeError as e:
            print(f" Ошибка возраста: {e}")
        except Exception as e:
            print(f" Ошибка при создании пользователя: {e}")

    def show_events(self):
        print("\n" + "="*50)
        print("ДОСТУПНЫЕ МЕРОПРИЯТИЯ")
        print("="*50)
        
        if not self.events:
            print("В системе нет мероприятий.")
            return
        
        for i, event in enumerate(self.events, 1):
            print(f"{i}. {event.name}")
            print(f"   Дата: {event.date.strftime('%d.%m.%Y %H:%M')}")
            print(f"   Место: {event.venue}")
            print(f"   Возрастное ограничение: {event.get_age_restriction_info()}")
            print(f"   Доступно билетов: {event.available_tickets}/{event.total_tickets}")
            if event.tickets:
                price = event.tickets[0].price if event.tickets else "не указана"
                print(f"   Цена билета: {price} руб.")
            print()

    def show_users(self):
        print("\n" + "="*50)
        print("СПИСОК ПОЛЬЗОВАТЕЛЕЙ")
        print("="*50)
        
        if not self.users:
            print("В системе нет пользователей.")
            return
        
        for i, user in enumerate(self.users, 1):
            print(f"{i}. {user.name}")
            print(f"   Возраст: {user.age} лет")
            print(f"   Баланс: {user.balance} руб.")
            print(f"   Заказов: {len(user.orders)}")
            print()

    def book_tickets_interactive(self):
        print("\n" + "="*50)
        print("ПОКУПКА БИЛЕТОВ")
        print("="*50)
        
        try:
            if not self.events:
                print("В системе нет мероприятий. Сначала создайте мероприятие.")
                return
            
            if not self.users:
                print("В системе нет пользователей. Сначала создайте пользователя.")
                return
            
            self.show_events()
            try:
                event_choice = int(input("\nВыберите номер мероприятия: ").strip()) - 1
                if event_choice < 0 or event_choice >= len(self.events):
                    print("Неверный выбор мероприятия!")
                    return
                selected_event = self.events[event_choice]
            except ValueError:
                print("Неверный формат номера!")
                return
            
            if selected_event.available_tickets == 0:
                print(f" На мероприятие '{selected_event.name}' нет доступных билетов!")
                return
            
            self.show_users()
            try:
                user_choice = int(input("Выберите номер пользователя: ").strip()) - 1
                if user_choice < 0 or user_choice >= len(self.users):
                    print("Неверный выбор пользователя!")
                    return
                selected_user = self.users[user_choice]
            except ValueError:
                print("Неверный формат номера!")
                return
            
            try:
                selected_event.check_age_restriction(selected_user.age)
                print(f" Возрастная проверка пройдена! ({selected_user.age} лет)")
            except AgeRestrictionError as e:
                print(f" {e}")
                return
            
            print(f"\nВыбранное мероприятие: {selected_event.name}")
            print(f"Место: {selected_event.venue}")
            print(f"Дата: {selected_event.date.strftime('%d.%m.%Y %H:%M')}")
            print(f"Возрастное ограничение: {selected_event.get_age_restriction_info()}")
            print(f"Доступно билетов: {selected_event.available_tickets}")
            print(f"Цена билета: {selected_event.tickets[0].price if selected_event.tickets else 'неизвестна'} руб.")
            print(f"Пользователь: {selected_user.name} ({selected_user.age} лет)")
            print(f"Баланс пользователя: {selected_user.balance} руб.")
            
            try:
                ticket_count = int(input(f"\nВведите количество билетов для покупки (доступно {selected_event.available_tickets}): ").strip())
                if ticket_count <= 0:
                    print("Количество билетов должно быть положительным!")
                    return
                if ticket_count > selected_event.available_tickets:
                    print(f" Недостаточно билетов! Доступно: {selected_event.available_tickets}")
                    return
            except ValueError:
                print(" Неверный формат количества!")
                return
            
            ticket_price = selected_event.tickets[0].price if selected_event.tickets else 0
            total_cost = ticket_count * ticket_price
            
            print(f"\n Детали заказа:")
            print(f"Мероприятие: {selected_event.name}")
            print(f"Пользователь: {selected_user.name} ({selected_user.age} лет)")
            print(f"Количество билетов: {ticket_count}")
            print(f"Цена за билет: {ticket_price} руб.")
            print(f"Общая стоимость: {total_cost} руб.")
            print(f"Текущий баланс: {selected_user.balance} руб.")
            
            if total_cost > selected_user.balance:
                print(f" Недостаточно средств! Не хватает: {total_cost - selected_user.balance} руб.")
                return
            
            confirm = input(f"\n✅ Подтвердить покупку? (да/нет): ").strip().lower()
            if confirm not in ['да', 'д', 'yes', 'y']:
                print(" Покупка отменена пользователем.")
                return
            
            order = Order(selected_user, self)
            print(f"\n Создание заказа...")
            
            available_tickets = selected_event.get_unsold_tickets()[:ticket_count]
            tickets_added = 0
            
            for ticket in available_tickets:
                if order.add_ticket(ticket):
                    tickets_added += 1
                    print(f" Добавлен билет: {ticket.id}")
                else:
                    print(f" Не удалось добавить билет: {ticket.id}")
            
            if tickets_added == 0:
                print(" Не удалось добавить ни одного билета в заказ!")
                return
            
            print(f" Обработка оплаты...")
            if order.process_payment():
                print(" Оплата прошла успешно!")
                print(f" Новый баланс: {selected_user.balance} руб.")
                print(f" Куплено билетов: {tickets_added}")
                print(f" Номер заказа: {order.id}")
                print(f" Всего заказов в системе: {len(self.orders)}")
            else:
                print(" Ошибка при оплате заказа!")
            
        except AgeRestrictionError as e:
            print(f" Возрастное ограничение: {e}")
        except TicketBookingError as e:
            print(f" Ошибка бронирования: {e}")
        except Exception as e:
            print(f" Неизвестная ошибка: {e}")

    def show_user_orders(self):
        print("\n" + "="*50)
        print("ИСТОРИЯ ЗАКАЗОВ")
        print("="*50)
        
        if not self.users:
            print("В системе нет пользователей.")
            return
        
        self.show_users()
        try:
            user_choice = int(input("\nВыберите номер пользователя: ").strip()) - 1
            if user_choice < 0 or user_choice >= len(self.users):
                print("Неверный выбор пользователя!")
                return
            selected_user = self.users[user_choice]
            
            if not selected_user.orders:
                print(f"У пользователя {selected_user.name} нет заказов.")
                return
            
            print(f"\n Заказы пользователя {selected_user.name}:")
            for i, order in enumerate(selected_user.orders, 1):
                print(f"{i}. Заказ {order.id}")
                print(f"   Статус: {order.status.value}")
                print(f"   Дата: {order.created_at.strftime('%d.%m.%Y %H:%M')}")
                print(f"   Билетов: {len(order.tickets)}")
                print(f"   Сумма: {order.get_total_price()} руб.")
                if order.tickets:
                    print(f"   Мероприятие: {order.tickets[0].event.name}")
                print()
                
        except ValueError:
            print("Неверный формат номера!")
        except Exception as e:
            print(f"Ошибка: {e}")

    def manage_user_balance(self):
        print("\n" + "="*50)
        print("УПРАВЛЕНИЕ БАЛАНСОМ")
        print("="*50)
        
        if not self.users:
            print("В системе нет пользователей.")
            return
        
        self.show_users()
        try:
            user_choice = int(input("\nВыберите номер пользователя: ").strip()) - 1
            if user_choice < 0 or user_choice >= len(self.users):
                print("Неверный выбор пользователя!")
                return
            selected_user = self.users[user_choice]
            
            print(f"\nТекущий баланс {selected_user.name}: {selected_user.balance} руб.")
            print("\n1. Пополнить баланс")
            print("2. Вернуться в меню")
            
            choice = input("Выберите действие (1-2): ").strip()
            
            if choice == '1':
                amount_str = input("Введите сумму для пополнения: ").strip()
                try:
                    amount = float(amount_str)
                    selected_user.deposit(amount)
                    print(f" Баланс успешно пополнен на {amount} руб.")
                    print(f" Новый баланс: {selected_user.balance} руб.")
                except NegativeValueError as e:
                    print(f" Ошибка: {e}")
                except ValueError:
                    print(" Неверный формат суммы!")
            
        except ValueError:
            print("Неверный формат номера!")
        except Exception as e:
            print(f" Ошибка: {e}")

    def demo_error_handling(self):
        print("\n" + "="*50)
        print("ДЕМОНСТРАЦИЯ ОБРАБОТКИ ОШИБОК")
        print("="*50)
        
        try:
            print("\n1. Попытка резервирования отрицательного количества билетов:")
            event = self.events[0] if self.events else Event("Тест", datetime.now(), "Тест", 10)
            event.reserve_tickets(-1)
            
        except NegativeValueError as e:
            print(f"   Перехвачена ошибка: {e}")
        
        try:
            print("\n2. Попытка резервирования слишком большого количества билетов:")
            event.reserve_tickets(1000)
            
        except NotEnoughTicketsError as e:
            print(f"   Перехвачена ошибка: {e}")
        
        try:
            print("\n3. Попытка оплаты при недостаточном балансе:")
            user = User("Тестовый пользователь", 25, 100)
            user.charge(500)
            
        except InsufficientFundsError as e:
            print(f"   Перехвачена ошибка: {e}")
        
        try:
            print("\n4. Попытка покупки билета с возрастным ограничением:")
            if self.events and self.users:
                adult_event = None
                for event in self.events:
                    if event.age_restriction == 18:
                        adult_event = event
                        break
                
                young_user = None
                for user in self.users:
                    if user.age < 18:
                        young_user = user
                        break
                
                if adult_event and young_user:
                    adult_event.check_age_restriction(young_user.age)
                else:
                    print("   Для демонстрации нужны мероприятие 18+ и пользователь младше 18 лет")
            
        except AgeRestrictionError as e:
            print(f"   Перехвачена ошибка: {e}")
        
        try:
            print("\n5. Попытка создания пользователя с некорректным возрастом:")
            user = User("Тестовый пользователь", -5, 100)
            
        except InvalidAgeError as e:
            print(f"   Перехвачена ошибка: {e}")

    def demo_serialization(self):
        print("\n" + "="*50)
        print("ДЕМОНСТРАЦИЯ СЕРИАЛИЗАЦИИ ДАННЫХ")
        print("="*50)
        
        if not self.events or not self.users:
            print("❌ Нет данных для сохранения. Сначала создайте тестовые данные или добавьте мероприятия и пользователей.")
            return
        
        if not self.orders:
            try:
                print("\n🔄 Создание тестового заказа для демонстрации...")
                event = self.events[0]
                user = self.users[0]
                
                if event.available_tickets > 0 and user.age >= event.age_restriction:
                    order = Order(user, self)
                    available_tickets = event.get_unsold_tickets()[:1] 
                    if available_tickets:
                        order.add_ticket(available_tickets[0])
                        order.process_payment()
                        print(" Тестовый заказ создан и оплачен!")
                else:
                    print(" Не удалось создать тестовый заказ (проверьте возрастные ограничения и доступность билетов)")
            except Exception as e:
                print(f" Не удалось создать тестовый заказ: {e}")
        
        print(f"\n Текущее состояние системы перед сохранением:")
        print(f"   Мероприятий: {len(self.events)}")
        print(f"   Пользователей: {len(self.users)}")
        print(f"   Заказов: {len(self.orders)}")
        
        print("\n1. Сохранение данных в файлы...")
        BookingSystemSerializer.save_to_json(self, "booking_data.json")
        BookingSystemSerializer.save_to_xml(self, "booking_data.xml")
        
        print("\n2. Загрузка данных из файлов...")
        events_from_json, users_from_json = BookingSystemSerializer.load_from_json("booking_data.json")
        events_from_xml, users_from_xml = BookingSystemSerializer.load_from_xml("booking_data.xml")
        
        print(f"\n3. Результаты загрузки:")
        print(f"   Из JSON: {len(events_from_json)} мероприятий, {len(users_from_json)} пользователей")
        print(f"   Из XML: {len(events_from_xml)} мероприятий, {len(users_from_xml)} пользователей")
        
        total_orders_json = sum(len(user.orders) for user in users_from_json)
        total_orders_xml = sum(len(user.orders) for user in users_from_xml)
        
        print(f"   Всего заказов в JSON: {total_orders_json}")
        print(f"   Всего заказов в XML: {total_orders_xml}")
        
        if users_from_json and total_orders_json > 0:
            print(f"\n4. Пример загруженного пользователя с заказами (из JSON):")
            for user in users_from_json:
                if user.orders:
                    user_with_orders = user
                    break
            else:
                user_with_orders = users_from_json[0]
                
            print(f"   {user_with_orders.name} (Возраст: {user_with_orders.age} лет, Баланс: {user_with_orders.balance} руб.)")
            print(f"   Заказов: {len(user_with_orders.orders)}")
            
            if user_with_orders.orders:
                order = user_with_orders.orders[0]
                print(f"   Первый заказ: {order.id}")
                print(f"   Статус: {order.status.value}")
                print(f"   Билетов: {len(order.tickets)}")
                if order.tickets:
                    print(f"   Мероприятие: {order.tickets[0].event.name}")
                    print(f"   Стоимость: {order.get_total_price()} руб.")
        
        if events_from_json:
            print(f"\n5. Пример загруженного мероприятия (из JSON):")
            event = events_from_json[0]
            print(f"   {event.name}")
            print(f"   Доступно билетов: {event.available_tickets}")
            print(f"   Всего билетов: {len(event.tickets)}")
            print(f"   Проданных билетов: {sum(1 for ticket in event.tickets if ticket.is_sold)}")
            print(f"   Возрастное ограничение: {event.get_age_restriction_info()}")

    def show_statistics(self):
        print("\n" + "="*50)
        print("СТАТИСТИКА СИСТЕМЫ")
        print("="*50)
        
        total_orders = len(self.orders)
        total_tickets_sold = sum(len(order.tickets) for order in self.orders if order.status.value == "оплачен")
        total_revenue = sum(order.get_total_price() for order in self.orders if order.status.value == "оплачен")
        
        print(f" Мероприятий в системе: {len(self.events)}")
        print(f" Пользователей в системе: {len(self.users)}")
        print(f" Всего заказов: {total_orders}")
        print(f" Проданно билетов: {total_tickets_sold}")
        print(f" Общая выручка: {total_revenue} руб.")
        
        print(f"\n Детали по мероприятиям:")
        for event in self.events:
            sold_tickets = event.total_tickets - event.available_tickets
            print(f"  - {event.name}: {sold_tickets}/{event.total_tickets} билетов продано ({event.get_age_restriction_info()})")
        
        print(f"\n Возрастная статистика пользователей:")
        adult_users = [user for user in self.users if user.age >= 18]
        young_users = [user for user in self.users if user.age < 18]
        print(f"  - Взрослых пользователей (18+): {len(adult_users)}")
        print(f"  - Несовершеннолетних пользователей: {len(young_users)}")
        
        print(f"\n Статистика заказов:")
        paid_orders = [order for order in self.orders if order.status.value == "оплачен"]
        reserved_orders = [order for order in self.orders if order.status.value == "забронирован"]
        cancelled_orders = [order for order in self.orders if order.status.value == "отменен"]
        
        print(f"  - Оплаченных заказов: {len(paid_orders)}")
        print(f"  - Забронированных заказов: {len(reserved_orders)}")
        print(f"  - Отмененных заказов: {len(cancelled_orders)}")

def main():
    system = BookingSystem()
    
    while True:
        print("\n" + "="*50)
        print(" СИСТЕМА БРОНИРОВАНИЯ БИЛЕТОВ (С ВОЗРАСТНЫМИ ОГРАНИЧЕНИЯМИ)")
        print("="*50)
        print("1. Создать тестовые данные")
        print("2. Создать мероприятие (ручной ввод)")
        print("3. Создать пользователя (ручной ввод)")
        print("4. Показать все мероприятия")
        print("5. Показать всех пользователей")
        print("6. КУПИТЬ БИЛЕТЫ (с проверкой возраста)")
        print("7. Показать историю заказов")
        print("8. Управление балансом")
        print("9. Демонстрация обработки ошибок")
        print("10. Демонстрация сериализации")
        print("11. Показать статистику")
        print("12. Выйти")
        
        choice = input("\nВыберите действие (1-12): ").strip()
        
        try:
            if choice == '1':
                system.create_sample_data()
            elif choice == '2':
                system.create_event_interactive()
            elif choice == '3':
                system.create_user_interactive()
            elif choice == '4':
                system.show_events()
            elif choice == '5':
                system.show_users()
            elif choice == '6':
                system.book_tickets_interactive()
            elif choice == '7':
                system.show_user_orders()
            elif choice == '8':
                system.manage_user_balance()
            elif choice == '9':
                system.demo_error_handling()
            elif choice == '10':
                system.demo_serialization()
            elif choice == '11':
                system.show_statistics()
            elif choice == '12':
                print("Выход из программы...")
                break
            else:
                print("Неверный выбор. Пожалуйста, выберите от 1 до 12.")
        except Exception as e:
            print(f"Произошла непредвиденная ошибка: {e}")

if __name__ == "__main__":
    main()