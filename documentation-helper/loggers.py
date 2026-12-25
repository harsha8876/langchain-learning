class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    RESET = "\033[0m"


def log_header(message: str) -> None:
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== {message} ==={Colors.RESET}")


def log_info(message: str) -> None:
    print(f"{Colors.CYAN}ℹ {message}{Colors.RESET}")


def log_sucess(message: str) -> None:
    print(f"{Colors.GREEN}✔ {message}{Colors.RESET}")


log_success = log_sucess  # correctly spelled alias


def log_warning(message: str) -> None:
    print(f"{Colors.YELLOW}⚠ {message}{Colors.RESET}")


def log_error(message: str) -> None:
    print(f"{Colors.RED}✖ {message}{Colors.RESET}")
