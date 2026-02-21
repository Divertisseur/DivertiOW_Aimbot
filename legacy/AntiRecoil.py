from ctypes import windll
from time import sleep
from win32gui import GetForegroundWindow, GetWindowText
print("Soldier anti recoil V1.0 by Divertisseur")
print("----------------------------------------")
IngameSens=float(input("Ingame sensiblity :"))
DPI=float(input("Mouse DPI :"))
Movement=int((5*6/IngameSens)-((1100-DPI)/400))
print("Soldier anti recoil started, enjoy !")
while True:
    if windll.user32.GetKeyState(0x01)>1 and GetWindowText (GetForegroundWindow())=='Overwatch':
     sleep(0.3)
     while windll.user32.GetKeyState(0x01)>1 :
        windll.user32.mouse_event(1,0,Movement,0,0)
        sleep(0.0152)
