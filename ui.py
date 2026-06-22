from logic import process_formula


def print_menu():
    print("\n" + "~" * 50)
    print(" " * 12 + "КАЛЬКУЛЯТОР ФОРМУЛ")
    print("~" * 50)
    print("1. Упростить формулу")
    print("2. Упростить и вычислить формулу")
    print("3. Выход")
    print("=" * 50)

def main():
    while True:
        print_menu()
        try:
            choice = input("Выберите пункт меню (1-3): ").strip()
            
            if choice == '1':
                expr = input("Введите формулу (например, a*b + c*b): ").strip()
                simplified, _ = process_formula(expr)
                print(f"\nУпрощенная формула: {simplified}")
                
            elif choice == '2':
                expr = input("Введите формулу: ").strip()
                
                #Запрос переменных
                vars_input = input("Введите значения переменных (формат a=2 b=3): ").strip()
                variables = {}
                if vars_input:
                    for pair in vars_input.split():
                        if '=' in pair:
                            name, val = pair.split('=')
                            variables[name.strip()] = int(val.strip())
                
                simplified, result = process_formula(expr, variables)
                print(f"\nУпрощенная формула: {simplified}")
                print(f"Результат вычисления: {result}")
                
            elif choice == '3':
                print("\nДо свидания!")
                break
            else:
                print("Ошибка: выберите пункт от 1 до 3.")
                
        except ValueError as e:
            print(f"\nОшибка ввода/парсинга: {e}")
        except ZeroDivisionError as e:
            print(f"\nМатематическая ошибка: {e}")
        except Exception as e:
            print(f"\nНепредвиденная ошибка: {e}")

if __name__ == "__main__":
    main()