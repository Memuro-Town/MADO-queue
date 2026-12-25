"""
printer.py — レシートプリンターモジュール

ESC/POSバイト列の構築と印刷を担当する。
app.py から分離し、保守性を向上させる。
"""

from datetime import datetime
import os
import socket
import sys
from threading import Lock

# ---------------------------------------------------------------------------
# 設定
# ---------------------------------------------------------------------------

PRINTER_NAME = os.environ.get('PRINTER_NAME', 'POS-80C (copy 1)')
PRINTER_VID = int(os.environ.get('PRINTER_VID', '0x04b8'), 16)
PRINTER_PID = int(os.environ.get('PRINTER_PID', '0x0e20'), 16)


# ---------------------------------------------------------------------------
# ESC/POS データ構築
# ---------------------------------------------------------------------------

def _build_escpos_data(category, button_text, number, timestamp_str, encoding='cp932'):
    """ESC/POSバイト列を組み立てる。プリンター側の既定コードページ(cp932/Shift_JIS)に合わせる。"""
    ESC = b'\x1b'
    GS = b'\x1d'

    def s(text):
        return text.encode(encoding, errors='replace')

    try:
        dt = datetime.fromisoformat(timestamp_str)
        formatted_time = dt.strftime('%m.%d-%H:%M:%S')
    except Exception:
        formatted_time = timestamp_str or ''

    data = ESC + b'@'            # 初期化
    data += ESC + b'a\x01'        # 中央揃え
    data += GS + b'!\x01'        # 縦2倍
    data += s(f'カテゴリ: {category}\n')
    data += s(f'用途: {button_text}\n\n')
    data += s(f'日時: {formatted_time}\n\n')
    data += GS + b'!\x33'        # 縦横4倍
    data += s(f'番号: {number}\n\n')
    data += GS + b'!\x00'        # 通常サイズに戻す
    if category != 'A':
        data += s('カテゴリAの方を先に\nご案内する場合があります\n')
    data += GS + b'V\x41\x30'     # 48ドット送ってからカット
    return data


# ---------------------------------------------------------------------------
# Windows 印刷
# ---------------------------------------------------------------------------

def _print_windows(data):
    """Windows: win32print でRAW送信（2枚）"""
    import win32print
    for copy in range(2):
        h = win32print.OpenPrinter(PRINTER_NAME)
        try:
            win32print.StartDocPrinter(h, 1, (f'ticket-{copy+1}', None, 'RAW'))
            try:
                win32print.StartPagePrinter(h)
                win32print.WritePrinter(h, data)
                win32print.EndPagePrinter(h)
            finally:
                win32print.EndDocPrinter(h)
        finally:
            win32print.ClosePrinter(h)


# ---------------------------------------------------------------------------
# Linux 印刷
# ---------------------------------------------------------------------------

_usb_dev = None


def _get_usb_dev():
    global _usb_dev
    if _usb_dev is None:
        import usb.core
        import usb.util

        dev = usb.core.find(idVendor=PRINTER_VID, idProduct=PRINTER_PID)
        if dev is None:
            raise RuntimeError('USB printer not found')
        cfg = dev.get_active_configuration()
        for intf in sorted(cfg, key=lambda item: item.bInterfaceClass != 7):
            if intf.bAlternateSetting != 0:
                continue
            endpoint = next((ep for ep in intf
                             if usb.util.endpoint_direction(ep.bEndpointAddress) == usb.util.ENDPOINT_OUT
                             and usb.util.endpoint_type(ep.bmAttributes) == usb.util.ENDPOINT_TYPE_BULK), None)
            if endpoint is None:
                continue
            number = intf.bInterfaceNumber
            if dev.is_kernel_driver_active(number):
                dev.detach_kernel_driver(number)
            usb.util.claim_interface(dev, number)
            _usb_dev = (dev, endpoint.bEndpointAddress)
            break
        else:
            raise RuntimeError('USB printer Bulk OUT endpoint not found')
    return _usb_dev


def _print_linux(data):
    dev, endpoint = _get_usb_dev()
    for _ in range(2):
        dev.write(endpoint, data, timeout=5000)

_bluetooth_print_lock = Lock()


def _print_bluetooth(data):
    """Linux: paired Bluetooth Classic printer via RFCOMM."""
    address = os.environ.get('PRINTER_BT_ADDRESS')
    if not address:
        raise RuntimeError('PRINTER_BT_ADDRESS is required for Bluetooth printing')
    channel = int(os.environ.get('PRINTER_BT_CHANNEL', '1'))
    if not 1 <= channel <= 30:
        raise ValueError('PRINTER_BT_CHANNEL must be between 1 and 30')

    with _bluetooth_print_lock, socket.socket(
        socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM
    ) as connection:
        connection.settimeout(8)
        connection.connect((address, channel))
        for _ in range(2):
            connection.sendall(data)


# ---------------------------------------------------------------------------
# メインエントリ
# ---------------------------------------------------------------------------

def print_ticket(category, button_text, number, timestamp_str):
    """レシートプリンターにチケットを印刷する。カテゴリDは印刷せず成功扱いにする。"""
    if category == 'D':
        return True
    try:
        # プリンター本体がcp932(Shift_JIS)を前提としているため、OSに関わらずcp932を使う
        data = _build_escpos_data(category, button_text or '', number, timestamp_str or '', 'cp932')
        if sys.platform == 'win32':
            _print_windows(data)
        elif os.environ.get('PRINTER_TRANSPORT', 'usb') == 'bluetooth':
            _print_bluetooth(data)
        else:
            _print_linux(data)
        print(f'[print_ticket] 印刷完了: カテゴリ={category} 番号={number}')
        return True
    except Exception as e:
        print(f'[print_ticket] error: {e}')
        return False
