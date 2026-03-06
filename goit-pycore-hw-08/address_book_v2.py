from collections import UserDict
from datetime import datetime, timedelta


class Field:
    def __init__(self, value: str) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value: str) -> None:
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Phone must be 10 digits")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value: str) -> None:
        try:
            datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        super().__init__(value)


class Record:
    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None

    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        found = self.find_phone(old_phone)
        if found is None:
            raise ValueError("Phone not found")
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                break

    def find_phone(self, phone: str) -> Phone | None:
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, value: str) -> None:
        self.birthday = Birthday(value)

    def __str__(self) -> str:
        phones_str = "; ".join(p.value for p in self.phones)
        result = f"Contact name: {self.name.value}, phones: {phones_str}"
        if self.birthday:
            result += f", birthday: {self.birthday.value}"
        return result


class AddressBook(UserDict[str, Record]):
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def delete(self, name: str) -> None:
        del self.data[name]

    def get_upcoming_birthdays(self) -> list[dict[str, str]]:
        today = datetime.today().date()
        result: list[dict[str, str]] = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            try:
                birth_date = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
            except ValueError:
                continue

            next_birthday = birth_date.replace(year=today.year)
            if next_birthday < today:
                next_birthday = next_birthday.replace(year=today.year + 1)

            days_until = (next_birthday - today).days
            if days_until > 7:
                continue

            congratulation_date = next_birthday
            weekday = congratulation_date.weekday()
            if weekday == 5:
                congratulation_date = congratulation_date + timedelta(days=2)
            elif weekday == 6:
                congratulation_date = congratulation_date + timedelta(days=1)

            result.append(
                {
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%Y-%m-%d"),
                }
            )

        result.sort(key=lambda x: x["congratulation_date"])
        return result
