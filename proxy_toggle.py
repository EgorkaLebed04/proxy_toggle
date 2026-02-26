import winreg
import sys

# Путь к ключу реестра
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
REG_AUTODETECT = "AutoDetect"
REG_PROXY_ENABLE = "ProxyEnable"

def get_auto_proxy_state():
    """Читает состояние AutoDetect"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(reg_key, REG_AUTODETECT)
        winreg.CloseKey(reg_key)
        return bool(value)
    except FileNotFoundError:
        return False
    except Exception:
        return None

def get_proxy_enable_state():
    """Читает состояние ProxyEnable"""
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(reg_key, REG_PROXY_ENABLE)
        winreg.CloseKey(reg_key)
        return bool(value)
    except FileNotFoundError:
        return False
    except Exception:
        return None

def set_proxy_states(enable):
    """
    Устанавливает оба параметра: AutoDetect и ProxyEnable
    """
    try:
        reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_ALL_ACCESS)
        winreg.SetValueEx(reg_key, REG_AUTODETECT, 0, winreg.REG_DWORD, 1 if enable else 0)
        winreg.SetValueEx(reg_key, REG_PROXY_ENABLE, 0, winreg.REG_DWORD, 1 if enable else 0)
        winreg.CloseKey(reg_key)
        return True
    except PermissionError:
        print("❌ Ошибка: требуется запустить программу от имени администратора.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"❌ Не удалось изменить настройку: {e}", file=sys.stderr)
        return False

def show_current_states():
    """Показывает актуальные значения обоих параметров"""
    auto_state = get_auto_proxy_state()
    proxy_state = get_proxy_enable_state()

    if auto_state is None or proxy_state is None:
        print("❌ Нет доступа к реестру. Запустите от имени администратора.")
        return False

    print(f"\n📊 Текущие настройки:")
    print(f"   Автоопределение прокси: {'ВКЛЮЧЕНО' if auto_state else 'ВЫКЛЮЧЕНО'}")
    print(f"   Использовать прокси-сервер: {'ВКЛЮЧЕНО' if proxy_state else 'ВЫКЛЮЧЕНО'}")
    return True

def main():
    print("┌─────────────────────────────────────┐")
    print("│   Управление прокси-настройками     │")
    print("└─────────────────────────────────────┘")
    print("Команды:")
    print("  Enter — переключить состояние обоих параметров")
    print("  s или 1 — показать текущее состояние")
    print("  q или 0 — выход\n")

    while True:
        try:
            # Всегда читаем актуальное состояние
            if not show_current_states():
                return  # Если нет доступа — выходим

            user_input = input("\nОжидание (Enter/q/s): ").strip().lower()

            if user_input in ('q', '0'):
                print("👋 Выход из программы.")
                break
            elif user_input in ('s', '1'):
                continue  # Просто покажем ещё раз
            elif user_input == '':
                current_state = get_auto_proxy_state()
                if current_state is None:
                    print("❌ Доступ к реестру запрещён.")
                    continue

                new_state = not current_state
                print(f"\n🔄 Переключаю оба параметра → {'ВКЛЮЧЕНО' if new_state else 'ВЫКЛЮЧЕНО'}")
                if set_proxy_states(new_state):
                    print("✅ Успешно применено.")
                else:
                    print("❌ Ошибка при применении.")
            else:
                print("❗ Неизвестная команда. Используйте: Enter, s, q или 0.")

        except KeyboardInterrupt:
            print("\n\n👋 Программа завершена (Ctrl+C).")
            break
        except EOFError:
            break

if __name__ == "__main__":
    main()