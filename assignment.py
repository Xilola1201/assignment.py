import json
from math import ceil


def parse_line(line):
    cleaned = line.rstrip("\n")
    parts = cleaned.split(",")
    if len(parts) != 2:
        raise ValueError("expected 2 values")

    dish = parts[0].strip().lower()
    portions_str = parts[1].strip()

    if not portions_str.isdigit():
        raise ValueError("portions must be a whole number")

    portions = int(portions_str)
    if portions < 1 or portions > 150:
        raise ValueError("portions must be from 1 to 150")

    return (dish, portions)


def trolleys_needed(portions):
    return ceil(portions / 20)


def load_totals(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def main():
    totals = load_totals("totals.json")

    lines = []
    found = True
    try:
        with open("today.csv", "r", encoding="utf-8") as f:
            f.readline()
            for line in f:
                lines.append(line)
    except FileNotFoundError:
        print("File today.csv not found")
        found = False

    if found:
        accepted = 0
        rejected = 0
        today_portions = 0
        errors = []

        line_num = 1
        for line in lines:
            line_num += 1
            if line.strip() == "":
                continue

            try:
                dish, portions = parse_line(line)
            except ValueError as error:
                rejected += 1
                errors.append(f"line {line_num}: {error}")
            else:
                totals[dish] = totals.get(dish, 0) + portions
                today_portions += portions
                accepted += 1

        with open("errors.txt", "w", encoding="utf-8") as f:
            for err in errors:
                f.write(err + "\n")

        with open("totals.json", "w", encoding="utf-8") as f:
            json.dump(totals, f, indent=2)

        with open("history.txt", "a", encoding="utf-8") as f:
            f.write(f"{accepted} accepted, {rejected} rejected, {today_portions} portions\n")

        print(f"Accepted orders: {accepted}")
        print(f"Rejected orders: {rejected}")
        print(f"Portions today: {today_portions}")
        print(f"Trolleys needed: {trolleys_needed(today_portions)}")

        if not totals:
            print("Totals: none")
        else:
            print("Totals:")
            for dish, total_portions in totals.items():
                print(f"  {dish}: {total_portions}")

            top_dish = None
            top_portions = -1
            for dish, total_portions in totals.items():
                if total_portions > top_portions:
                    top_portions = total_portions
                    top_dish = dish
            print(f"Top dish: {top_dish} ({top_portions} portions)")


if name == "main":
    assert parse_line("plov,80\n") == ("plov", 80)
    assert parse_line(" Salad , 30 ") == ("salad", 30)
    assert trolleys_needed(45) == 3
    assert trolleys_needed(40) == 2
    assert trolleys_needed(1) == 1
    assert load_totals("no_such_file.json") == {}

    main()