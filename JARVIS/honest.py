"""Catches a reply that says something was done when no command ran."""
import re, unicodedata
import config

VI = r"(?:mở|gửi|gọi|tắt|bật|đặt|xóa|xoá|lưu|tăng|giảm|phát|đóng|tạo|nhắn|thêm|hủy|huỷ|chuyển|khóa|khoá|chụp|ghi)"
EN = r"(?:opened|sent|called|turned|set|deleted|saved|closed|added|cancell?ed|locked|created|played|started)"
EN_ING = r"(?:opening|sending|calling|turning|setting|deleting|saving|closing|adding|cancell?ing|locking|creating|playing|starting)"
CLAIM = re.compile(
    rf"\b(?:tôi|mình|em) (?:đã|đang|vừa|sẽ) (?:\w+ )?{VI}\b"
    rf"|^(?:(?:vâng|dạ)[^.!?]{{0,20}}[,.] *)?(?:đã|đang) {VI}\b"
    rf"|\bi(?:'ve| have| just| have just) {EN}\b|\bi(?:'m| am| will|'ll) (?:now )?(?:{EN_ING}|open|send|call)\b"
    rf"|^(?:(?:yes|sure|certainly)[^.!?]{{0,10}}[,.] *)?{EN_ING}\b", re.I)
QUESTION = re.compile(r"\?|\b(?:chưa|không vậy|phải không|did you|have you|are you|what|why|when|gì|sao|nào)\b", re.I)
CHECK = ("[check] No tool was called, so nothing has happened. If the user asked for an action, call the right tool now. "
         "If you cannot, say plainly that it was not done and why. Do not claim anything you did not do.")

def claims(request, reply):
    nfc = lambda s: unicodedata.normalize("NFC", s or "").strip()
    return bool(CLAIM.search(nfc(reply))) and not QUESTION.search(nfc(request))

def not_done(lang):
    if (lang or config.spoken) == "vi":
        return "Tôi chưa thực hiện việc đó, thưa Ngài: không có lệnh nào được chạy. Ngài nói lại cụ thể hơn giúp tôi."
    return "I have not done that, sir: no command ran. Please say it again more precisely."
