from PIL import Image
import qrcode


logo = False

# Create a QR code object
qr = qrcode.QRCode(version=1, box_size=10, border=5)

# Define the data to be encoded in the QR code
data = r"https://forms.gle/FHCG8WZFda7wpgqc8"
fileName = 'Servants registration form'


# Add the data to the QR code object
qr.add_data(data)

# Make the QR code
qr.make(fit=True)

# Create an image from the QR code
img = qr.make_image(fill_color="black", back_color="white")

if logo:
    # Open the logo or image file
    logo = Image.open(r"C:\Users\haniz\Code Projects\QR code Generation\images\coptic_cross.png")

    # Resize the logo or image if needed
    logo = logo.resize((200, 200))

    # Position the logo or image in the center of the QR code
    img_w, img_h = img.size
    logo_w, logo_h = logo.size
    pos = ((img_w - logo_w) // 2, (img_h - logo_h) // 2)

    # Paste the logo or image onto the QR code
    img.paste(logo, pos)

# Save the QR code image with logo or image
print(f'Saving image to {fileName}.png')
img.save(f"{fileName}.png")