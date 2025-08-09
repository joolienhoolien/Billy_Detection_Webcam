import glob
import os
import smtplib
from email.message import EmailMessage

def clean_images_folder():
    images = glob.glob("images/*.png")
    for image in images:
        os.remove(image)

SENDER = "jpk06571@gmail.com"
RECEIVER = "jpk06571@gmail.com"
PASSWORD = "lgqvummlqnjtknms"

def send_email(image_path):
    email_message = EmailMessage()
    email_message['Subject'] = 'New Billy Detection!'
    email_message.set_content("BILLY HAS BEEN DETECTED!")

    with open(image_path, "rb") as image_file:
        image = image_file.read()
    email_message.add_attachment(image, maintype="image", subtype='png')
    gmail = smtplib.SMTP('smtp.gmail.com', 587)
    gmail.ehlo()
    gmail.starttls()
    gmail.login(SENDER, PASSWORD)
    gmail.sendmail(SENDER, RECEIVER, email_message.as_string())
    gmail.quit()
    clean_images_folder()

if __name__ == '__main__':
    send_email("images/56.png")