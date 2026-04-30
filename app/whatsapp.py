import urllib.parse
import webbrowser


def normalize_phone_number(phone: str, default_country_code: str = "91") -> str:
    phone = str(phone or "").strip()
    phone = phone.replace("+", "").replace(" ", "").replace("-", "").replace("(", "").replace(")", "")

    if len(phone) == 10:
        phone = default_country_code + phone

    return phone


def open_whatsapp_message(phone: str, message: str):
    phone = normalize_phone_number(phone)

    if not phone:
        raise ValueError("Customer phone number is required.")

    encoded_message = urllib.parse.quote(message)
    url = f"https://wa.me/{phone}?text={encoded_message}"

    webbrowser.open(url)