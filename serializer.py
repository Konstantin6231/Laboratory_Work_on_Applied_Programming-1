# -*- coding: utf-8 -*-"

import json
import xml.etree.ElementTree as ET
from datetime import datetime
from xml.dom import minidom

class EventSerializer:
    
    @staticmethod
    def to_dict(event) -> dict:
        return {
            "id": event.id,
            "name": event.name,
            "date": event.date.isoformat(),
            "venue": event.venue,
            "total_tickets": event.total_tickets,
            "available_tickets": event.available_tickets,
            "age_restriction": event.age_restriction,
            "tickets": [TicketSerializer.to_dict(ticket) for ticket in event.tickets]
        }

    @staticmethod
    def from_dict(data: dict):
        from models import Event
        
        event = Event(
            name=data['name'],
            date=datetime.fromisoformat(data['date']),
            venue=data['venue'],
            total_tickets=int(data['total_tickets']),
            age_restriction=int(data.get('age_restriction', 0))
        )
        event.id = data['id']
        event.available_tickets = int(data.get('available_tickets', event.total_tickets))
        
        event.tickets = []
        for ticket_data in data.get('tickets', []):
            ticket = TicketSerializer.from_dict(ticket_data, event)
            event.tickets.append(ticket)
        
        return event

class TicketSerializer:
    
    @staticmethod
    def to_dict(ticket) -> dict:

        return {
            "id": ticket.id,
            "price": ticket.price,
            "is_sold": ticket.is_sold,
            "event_id": ticket.event.id
        }

    @staticmethod
    def from_dict(data: dict, event):

        from models import Ticket
        
        ticket = Ticket(event, float(data['price']))
        ticket.id = data['id']
        ticket.is_sold = (str(data.get('is_sold', False)).lower() in ("true", "1", "yes"))
        return ticket

class UserSerializer:

    @staticmethod
    def to_dict(user) -> dict:

        return {
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "balance": user.balance,
            "orders": [OrderSerializer.to_dict(order) for order in user.orders]
        }

    @staticmethod
    def from_dict(data: dict):

        from models import User
        
        user = User(
            name=data['name'],
            age=int(data.get('age', 18)),
            initial_balance=float(data.get('balance', 0.0))
        )
        user.id = data['id']
        return user

class OrderSerializer:

    @staticmethod
    def to_dict(order) -> dict:

        return {
            "id": order.id,
            "user_id": order.user.id,
            "status": order.status.value,
            "created_at": order.created_at.isoformat(),
            "tickets": [ticket.id for ticket in order.tickets]  # Сохраняем только ID билетов
        }

    @staticmethod
    def from_dict(data: dict, user, all_tickets):

        from models import Order, OrderStatus
        
        order = Order.__new__(Order)
        order.user = user
        order.tickets = []
        order.status = OrderStatus(data['status'])
        order.created_at = datetime.fromisoformat(data['created_at'])
        order.id = data['id']
        for ticket_id in data.get('tickets', []):
            for ticket in all_tickets:
                if ticket.id == ticket_id:
                    order.tickets.append(ticket)
                    ticket.is_sold = True
                    break
        return order

class BookingSystemSerializer:

    @staticmethod
    def save_to_json(system, filename: str):

        data = {
            "events": [EventSerializer.to_dict(event) for event in getattr(system, 'events', [])],
            "users": [UserSerializer.to_dict(user) for user in getattr(system, 'users', [])],
            "orders": [OrderSerializer.to_dict(order) for order in getattr(system, 'orders', [])]
        }
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f" Данные успешно сохранены в {filename}")
        except Exception as e:
            print(f" Ошибка при сохранении в JSON: {e}")

    @staticmethod
    def load_from_json(filename: str):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            events = []
            all_tickets = []
            for event_data in data.get("events", []):
                event = EventSerializer.from_dict(event_data)
                events.append(event)
                all_tickets.extend(event.tickets)
            
            users = []
            user_map = {}
            for user_data in data.get("users", []):
                user = UserSerializer.from_dict(user_data)
                users.append(user)
                user_map[user.id] = user
            
            orders = []
            if data.get('orders'):
                for order_data in data.get('orders', []):
                    user_id = order_data.get('user_id')
                    user = user_map.get(user_id)
                    if not user:
                        continue
                    order = OrderSerializer.from_dict(order_data, user, all_tickets)
                    user.orders.append(order)
                    orders.append(order)
            else:
                for user_data in data.get('users', []):
                    user = user_map.get(user_data['id'])
                    if not user:
                        continue
                    for order_data in user_data.get('orders', []):
                        order = OrderSerializer.from_dict(order_data, user, all_tickets)
                        user.orders.append(order)
                        orders.append(order)
            
            print(f" Данные успешно загружены из {filename}")
            print(f"   Загружено: {len(events)} мероприятий, {len(users)} пользователей, {len(orders)} заказов")
            
            return events, users, orders
            
        except FileNotFoundError:
            print(f" Файл {filename} не найден. Возвращены пустые списки.")
            return [], [], []
        except Exception as e:
            print(f" Ошибка при загрузке из JSON: {e}")
            return [], [], []

    @staticmethod
    def save_to_xml(system, filename: str):
        try:
            root = ET.Element("booking_system")
            
            events_elem = ET.SubElement(root, "events")
            for event in getattr(system, 'events', []):
                event_elem = ET.SubElement(events_elem, "event")
                for key, value in EventSerializer.to_dict(event).items():
                    if key == "tickets":
                        tickets_elem = ET.SubElement(event_elem, "tickets")
                        for ticket in value:
                            ticket_elem = ET.SubElement(tickets_elem, "ticket")
                            for t_key, t_value in ticket.items():
                                t_child = ET.SubElement(ticket_elem, t_key)
                                t_child.text = str(t_value)
                    else:
                        child = ET.SubElement(event_elem, key)
                        child.text = str(value)
            
            users_elem = ET.SubElement(root, "users")
            for user in getattr(system, 'users', []):
                user_elem = ET.SubElement(users_elem, "user")
                for key, value in UserSerializer.to_dict(user).items():
                    if key == "orders":
                        orders_elem = ET.SubElement(user_elem, "orders")
                        for order in value:
                            order_elem = ET.SubElement(orders_elem, "order")
                            for o_key, o_value in order.items():
                                o_child = ET.SubElement(order_elem, o_key)
                                if o_key == "tickets":
                                    o_child.text = ",".join(o_value)
                                else:
                                    o_child.text = str(o_value)
                    else:
                        child = ET.SubElement(user_elem, key)
                        child.text = str(value)

            orders_top = getattr(system, 'orders', None)
            if orders_top is not None:
                orders_top_elem = ET.SubElement(root, "orders")
                for order in orders_top:
                    order_elem = ET.SubElement(orders_top_elem, "order")
                    for k, v in OrderSerializer.to_dict(order).items():
                        child = ET.SubElement(order_elem, k)
                        if k == 'tickets':
                            child.text = ",".join(v)
                        else:
                            child.text = str(v)
            
            xml_str=ET.tostring(root,encoding='utf-8')
            pretty_xml=minidom.parseString(xml_str).toprettyxml(indent=" ")

            with open(filename, 'w', encoding='utf-8') as f:
                f.write(pretty_xml)
            print(f" Данные успешно сохранены в {filename}")
        except Exception as e:
            print(f" Ошибка при сохранении в XML: {e}")

    @staticmethod
    def load_from_xml(filename: str):
        try:
            tree = ET.parse(filename)
            root = tree.getroot()
            
            events = []
            users = []
            all_tickets = []
            
            events_elem = root.find('events')
            if events_elem is not None:
                for event_elem in events_elem.findall('event'):
                    event_data = {}
                    for child in event_elem:
                        if child.tag == "tickets":
                            event_data["tickets"] = []
                            for ticket_elem in child.findall('ticket'):
                                ticket_data = {}
                                for t_child in ticket_elem:
                                    ticket_data[t_child.tag] = t_child.text
                                event_data["tickets"].append(ticket_data)
                        else:
                            event_data[child.tag] = child.text
                    
                    event_data['total_tickets'] = int(event_data['total_tickets'])
                    event_data['available_tickets'] = int(event_data['available_tickets'])
                    event_data['age_restriction'] = int(event_data.get('age_restriction', 0))
                    
                    event = EventSerializer.from_dict(event_data)
                    events.append(event)
                    all_tickets.extend(event.tickets)
            
            users_elem = root.find('users')
            user_map = {}
            if users_elem is not None:
                for user_elem in users_elem.findall('user'):
                    user_data = {}
                    for child in user_elem:
                        if child.tag == "orders":
                            user_data["orders"] = []
                            for order_elem in child.findall('order'):
                                order_data = {}
                                for o_child in order_elem:
                                    if o_child.tag == "tickets":
                                        order_data["tickets"] = o_child.text.split(",") if o_child.text else []
                                    else:
                                        order_data[o_child.tag] = o_child.text
                                user_data["orders"].append(order_data)
                        else:
                            user_data[child.tag] = child.text
                    
                    user_data['balance'] = float(user_data.get('balance', 0.0))
                    user_data['age'] = int(user_data.get('age', 18))
                    
                    user = UserSerializer.from_dict(user_data)
                    users.append(user)
                    user_map[user.id] = user
            
            orders = []
            orders_top_elem = root.find('orders')
            if orders_top_elem is not None:
                for order_elem in orders_top_elem.findall('order'):
                    order_data = {}
                    for child in order_elem:
                        if child.tag == 'tickets':
                            order_data['tickets'] = child.text.split(',') if child.text else []
                        else:
                            order_data[child.tag] = child.text
                    user_id = order_data.get('user_id')
                    user = user_map.get(user_id)
                    if not user:
                        continue
                    order = OrderSerializer.from_dict(order_data, user, all_tickets)
                    user.orders.append(order)
                    orders.append(order)
            else:
                for user_elem in users_elem.findall('user') if users_elem is not None else []:
                    uid = None
                    for child in user_elem:
                        if child.tag == 'id':
                            uid = child.text
                            break
                    if not uid:
                        continue
                    user = user_map.get(uid)
                    if not user:
                        continue

                    orders_block = user_elem.find('orders')
                    if orders_block is None:
                        continue
                    for order_elem in orders_block.findall('order'):
                        order_data = {}
                        for child in order_elem:
                            if child.tag == 'tickets':
                                order_data['tickets'] = child.text.split(',') if child.text else []
                            else:
                                order_data[child.tag] = child.text
                        order = OrderSerializer.from_dict(order_data, user, all_tickets)
                        user.orders.append(order)
                        orders.append(order)
            
            print(f" Данные успешно загружены из {filename}")
            print(f"   Загружено: {len(events)} мероприятий, {len(users)} пользователей, {len(orders)} заказов")
            
            return events, users, orders
            
        except FileNotFoundError:
            print(f" Файл {filename} не найден. Возвращены пустые списки.")
            return [], [], []
        except Exception as e:
            print(f" Ошибка при загрузке из XML: {e}")
            return [], [], []

    @staticmethod
    def save_orders_external(system, filename: str):
        data = {"orders": []}
        for order in getattr(system, "orders", []):
            od = {
                "id": order.id,
                "user_id": order.user.id,
                "status": order.status.value,
                "created_at": order.created_at.isoformat(),
                "total_price": float(getattr(order, "total_price", sum(t.price for t in getattr(order, "tickets", [])))),
                "tickets": []
            }
            for t in getattr(order, "tickets", []):
                od["tickets"].append({
                    "ticket_id": t.id,
                    "event_name": getattr(t.event, "name", ""),
                    "price": float(t.price)
                })
            data["orders"].append(od)

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    @staticmethod
    def load_orders_external(filename: str, events: list, users: list):

        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"❌ Файл {filename} не найден.")
            return []

        user_map = {u.id: u for u in users}
        all_tickets = []
        for ev in events:
            all_tickets.extend(getattr(ev, "tickets", []))

        restored_orders = []
        from models import Order, OrderStatus

        for od in data.get("orders", []):
            user_id = od.get("user_id")
            user = user_map.get(user_id)
            if user is None:
                print(f" Пропущен заказ {od.get('id')} — пользователь {user_id} не найден")
                continue

            order = Order.__new__(Order)
            order.id = od.get("id")
            order.user = user
            order.tickets = []
            order.status = OrderStatus(od.get("status"))
            order.created_at = datetime.fromisoformat(od.get("created_at"))
            order.total_price = float(od.get("total_price", 0.0))

            for t_obj in od.get("tickets", []):
                tid = t_obj.get("ticket_id")
                if tid is None:
                    continue
                ticket = next((t for t in all_tickets if t.id == tid), None)
                if ticket:
                    order.tickets.append(ticket)
                    ticket.is_sold = True
                else:
                    print(f" Билет {tid} в заказе {order.id} не найден в загруженных мероприятиях")

            if not hasattr(user, "orders"):
                user.orders = []
            user.orders.append(order)
            restored_orders.append(order)

        print(f" Восстановлено {len(restored_orders)} заказ(ов) из {filename}")
        return restored_orders
