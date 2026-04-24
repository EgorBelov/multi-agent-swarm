"""Простые цветные логи для консоли."""

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"


def log_researcher(message: str) -> None:
    print(f"{CYAN}🔍 Исследователь: {message}{RESET}")


def log_writer(message: str) -> None:
    print(f"{GREEN}✍️ Писатель: {message}{RESET}")


def log_editor(message: str) -> None:
    print(f"{YELLOW}📝 Редактор: {message}{RESET}")


def log_warning(message: str) -> None:
    print(f"{RED}⚠️ {message}{RESET}")


def log_system(message: str) -> None:
    print(f"{MAGENTA}{message}{RESET}")
