import glob

import cv2
from emailing import send_email
import datetime
import math

from threading import Thread

video = cv2.VideoCapture(0)
first_frame = None
status_list = []
FONT_SCALE = 2e-3
THICKNESS_SCALE = 1e-3
count = 1


while True:
    status = 0
    #Load the frame, convert it to grayscale, blur it
    check, frame = video.read()
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray_frame_gau = cv2.GaussianBlur(gray_frame, (21, 21), 0)

    #Detect motion
    if first_frame is None:
        first_frame = gray_frame_gau
    delta_frame = cv2.absdiff(first_frame, gray_frame_gau)
    #De-noise the image and increase contrast for easier processing
    thresh_frame = cv2.threshold(delta_frame, 35, 255, cv2.THRESH_BINARY)[1]
    dil_frame = cv2.dilate(thresh_frame, None, iterations=2)

    #Detect false positives
    contours, check = cv2.findContours(dil_frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        if cv2.contourArea(contour) < 3000: #If the object is too small, skip it
            continue
        x, y, w, h = cv2.boundingRect(contour) #Capture the box, position around the object
        if cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 1).any():
            status = 1
            cv2.imwrite(f"images/{count}.png",frame)
            count += 1
            all_images = glob.glob("images/*.png")
            middle_image = all_images[len(all_images) // 2]

    #Add timestamp
    h, w, _ = frame.shape
    font_scale = min(w, h) * FONT_SCALE
    thickness = math.ceil(min(w, h) * THICKNESS_SCALE)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(img=frame, text=now, org=(25, 25),
                fontFace=cv2.FONT_HERSHEY_TRIPLEX, fontScale=font_scale, color=(0,255,0),
                thickness=thickness, lineType=cv2.LINE_AA)

    #Send notification if object moves into, and then out of frame. Only on the frame they leave.
    status_list.append(status)
    status_list = status_list[-2:]
    if status_list[0] == 1 and status_list[1] == 0:
        email_thread = Thread(target=send_email, args=(middle_image,))
        email_thread.daemon = True
        email_thread.start()

    #Show the frame
    cv2.imshow('Video', frame)

    #Exit the program
    key = cv2.waitKey(1)
    if key == ord('q'):
        break

video.release()


