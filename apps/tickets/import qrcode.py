import qrcode

ticket_data = {
    "ticket_id": "1234567890",
    "event_name": "Concert Night",
    "event_date": "2024-07-15",
    "event_time": "19:00",
    "name": "John Doe",
}

data = f"""{ticket_data['ticket_id']}
    {ticket_data['event_name']}
    {ticket_data['event_date']}
    {ticket_data['event_time']}
    {ticket_data['name']}"""

qr = qrcode.QRCode(version=1, box_size=10, border=4)
qr.add_data(data)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("ticket_qr_code.png")

print("QR code generated and saved as 'ticket_qr_code.png'.")