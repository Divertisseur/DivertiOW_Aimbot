# Importation des librairies

from random import randint
from time import sleep, time
import pyMeow as pm
from PIL import Image
from mss.windows import MSS as mss
from win32con import SRCCOPY
from win32gui import FindWindow, GetWindowDC,ReleaseDC, GetForegroundWindow,GetWindowText,DeleteObject,GetClientRect
from win32ui import CreateDCFromHandle, CreateBitmap
from ctypes import windll
from PySimpleGUI import Text,Slider,Window,Button,Checkbox,Spin,Radio,Combo,theme
from tkinter.colorchooser import askcolor
from multiprocessing.pool import ThreadPool

# Création de deux threads 

pool = ThreadPool(processes=1)
pool2 = ThreadPool(processes=1)

# Détection de la couleur spécifiée sur l'écran

def GetOutline(colorDetection,Tolerance,OBSWINDOW,FOV):

	# Prise d'une capture d'écran de manière optimisée et indétectable par le jeu en passant par OBS

	dataBitMap = CreateBitmap()
	print(OBSWINDOW)
	hwnd = FindWindow(None, OBSWINDOW)
	wDC = GetWindowDC(hwnd)
	rect=GetClientRect(hwnd)
	left, top = int((rect[2] - FOV) // 2), int((rect[3] - FOV) // 2)
	right, bottom = int(left + FOV), int(top + FOV)
	width=right-left
	height=bottom-top
	dcObj = CreateDCFromHandle(wDC)
	cDC = dcObj.CreateCompatibleDC()
	dataBitMap.CreateCompatibleBitmap(dcObj, width, height)
	cDC.SelectObject(dataBitMap)
	cDC.BitBlt((0, 0), (width,height), dcObj, (left, top), SRCCOPY)
	signedIntsArray = dataBitMap.GetBitmapBits(True)
	im=Image.frombytes("RGB", (width,height), signedIntsArray, "raw", "BGRX")
	#im.show()
	dcObj.DeleteDC()
	cDC.DeleteDC()
	ReleaseDC(hwnd, wDC)
	DeleteObject(dataBitMap.GetHandle())
	thresholdR=colorDetection[0]
	thresholdG=colorDetection[1]
	thresholdB=colorDetection[2]
	xloc = []
	yloc = []
	color=list(im.getdata().convert('RGB'))

	# Détection de la couleur dans l'image

	for i in range(0,len(color)):

		if color[i][0] > thresholdR-Tolerance  and color[i][0] < thresholdR+Tolerance  and color[i][1]>thresholdG-Tolerance and color[i][1]<thresholdG+(Tolerance*2) and color[i][2]>thresholdB-Tolerance and color[i][2]<thresholdB+Tolerance :
			xloc.append(i % (FOV))
			yloc.append(i // (FOV))
	color.clear
	Npixels=len(xloc)
	if len(xloc)>50: # Vérification si la couleur est présente en quantité suffisante
		area=(max(xloc)-min(xloc))*(max(yloc)-min(yloc))
		OutlineFound=True
	else:
		OutlineFound=False
		area=0

	# Renvoyer la position des pixels de la couleur spécifiée, ainsi que si la couleur a été trouvée ou non, et le nombre de pixels
	return (xloc,yloc,OutlineFound,area,Npixels)


def CheckTarget(area,Npixels,xloc):

	# Elimine certains bugs où la couleur est détectée mais elle appartient à autre chose qu'à un ennemi.
	# Calcule l'aire à l'intérieur des pixels du contour pour choisir si le contour est valide ou non
	IsValid=True
	Signature=0
	if (Npixels>0):
		Signature=area/Npixels
	if (Signature<5 or area<400 or max(xloc)-min(xloc)<10): 
		IsValid=False
	return (IsValid,Signature)

def PrintOutline(xloc,yloc,FOV,showFOV,showOutlines,showoverlay,showText,x,y,OutlineFound,Signature,IsValid):
		
		# Affiche le contour trouvé sur l'écran, du texte, etc... purement visuel.
		pm.begin_drawing()
		if showFOV==True:
			pm.draw_circle_lines(x, y, FOV, pm.get_color("black"))
		if showText==True:
			pm.draw_text("Overwatch cheat by Divertisseur V1.1",10,10,15,pm.get_color("black"))
		if OutlineFound and IsValid:
			if showoverlay==True:
				widthbox=max(xloc)-min(xloc)
				heightbox=max(yloc)-min(yloc)
				pm.draw_rectangle_lines(min(xloc)+(x-FOV/2-8), min(yloc)+(y-FOV/2-20), widthbox, heightbox, pm.get_color("lighgreen"), lineThick = 2.0)
			if showText==True:
				pm.draw_text("Ennemy detected !",min(xloc)+(x-120),min(yloc)+(y-120),15,pm.get_color("yellow"))
			if showOutlines==True:
				for i in range (0, len(xloc)):
					pm.draw_pixel(xloc[i]+(x-FOV/2),yloc[i]+(y-FOV/2), pm.get_color("white"))
		pm.end_drawing()


def CursorSnap(xloc,yloc,speedX,speedY,Toggled,FOV,Triggerbot,AimJitter,IsValid,Bodyshots,Headshots,Feet):
		
		# La fonction qui se charge du mouvement de souris

		if IsValid:
			# Calcul de l'endroit où viser en fonction de la position des pixels (on fait une moyenne, avec un peu d'aléatoire)
			xavg=(sum(xloc)/len(xloc))+randint(-AimJitter,AimJitter)-8
			yavg=(sum(yloc)/len(yloc))+randint(-AimJitter,AimJitter)

			# Décalage de la visée sur l'axe y en fonction des préférences de l'utilisateur

			if Bodyshots:
				yavg=yavg-10
			if Headshots:
				yavg=yavg-30
			if Feet:
				yavg=yavg+10
			movementX=int(xavg-FOV/2)
			movementY=int(yavg-FOV/2)
			
			# Fonction triggerbot supplémentaire assez expérimentale
			if Triggerbot == True and movementX<28 and movementX>-28 and movementY<45 and movementY>-45:
				windll.user32.mouse_event(2,0 ,0, 0, 0)
				windll.user32.mouse_event(4,0 ,0, 0, 0)

			# Le mouvement de la souris
			if (Toggled==True) and (movementX<int(FOV))  and (movementX>int(-FOV)):
				if (movementX<int(10))  and (movementX>int(-10)) and (movementY<int(15) and (movementY>int(-15))):
					windll.user32.mouse_event(1,int(movementX/(10-speedX)) ,int(movementY/(10-speedY)), 0,0)
				else: 
					windll.user32.mouse_event(1,int(movementX/(9-speedX)) ,int(movementY/(9-speedY)), 0,0)


				
				
			
def Main(key,FPS):

	# Fonction principale pour le GUI

	sct = mss()
	mon=sct.monitors 
	pm.overlay_init(fps=FPS,title='DivertiAimbot')
	Color = (215, 40, 215)
	HideKey = 0x2D
	ShowGui=True
	while pm.overlay_loop() : #Boucle infinie du GUI
		t = time()
		values = window.read(timeout=0,timeout_key=0, close=False)
		values2 = window2.read(timeout=0,timeout_key=0, close=False)
		event =  window2.read(timeout=0,timeout_key=0, close=False)
		if event[0] =='Color picker' :
			Color = askcolor(title="Color detection")
			if Color==(None,None):
				Color = (210, 30, 210)
			else:
				Color= (Color[0][0],Color[0][1],Color[0][2])
		FPS=values[1][8]
		alpha=1-(values[1][7]/100)
		window.set_alpha(alpha)
		window2.set_alpha(alpha)
		OnlyClick=values[1][2]
		advanced_settings=values[1][13]
		ScreenID = values2[1][1]
		FOV=values[1][6]
		showoverlay=values[1][9]
		showText=values[1][10]
		showFOV=values[1][11]
		showOutlines=values[1][12]
		speedX=values[1][4]/10
		speedY=values[1][5]/10
		Toggled=values[1][0]
		SniperMode=values[1][1]
		Triggerbot=values[1][3]
		Tolerance = values2[1][0]
		AimJitter = values2[1][2]
		Bodyshots=values2[1][3]
		Headshots=values2[1][4]
		Feet=values2[1][5]
		OBSWINDOW=values2[1][6]
		width, height = mon[ScreenID]['width'], mon[ScreenID]['height']
		x, y = width // 2, height // 2
		bbox={'right':int(mon[ScreenID]['width']/2+FOV),'left':int(mon[ScreenID]['width']/2-FOV),'bottom':int(mon[ScreenID]['height']/2+FOV),'top':int(mon[ScreenID]['height']/2-FOV)}
		if SniperMode:
			key=0x02
		else:
			key=0x01
		if advanced_settings and ShowGui==True:
			window2.un_hide()
		else:
			window2.hide()
		if windll.user32.GetKeyState(HideKey)>1:
			ShowGui=not ShowGui
			if ShowGui==True:
				window.un_hide()
			else:
				window.hide()
			sleep(0.1)

		if GetWindowText (GetForegroundWindow())=='Overwatch':

			# Execution du scan de l'écran si le jeu est lancé, et du mouvement de la souris (sur 2 threads différents)

			async_result = pool.apply_async(GetOutline, (Color,Tolerance,OBSWINDOW,FOV))
			(xloc,yloc,OutlineFound,area,Npixels)=async_result.get()
			(IsValid,Signature)=CheckTarget(area,Npixels,xloc)
			PrintOutline(xloc,yloc,FOV,showFOV,showOutlines,showoverlay,showText,x,y,OutlineFound,Signature,IsValid)
			if OnlyClick==True:
				if windll.user32.GetKeyState(key)>1 :
					CursorSnap(xloc,yloc,speedX,speedY,Toggled,FOV,Triggerbot,AimJitter,IsValid,Bodyshots,Headshots,Feet)
			else:
					CursorSnap(xloc,yloc,speedX,speedY,Toggled,FOV,Triggerbot,AimJitter,IsValid,Bodyshots,Headshots,Feet)
			#print("Frame took " + str((time() - t)) + " seconds to process.")
			
		#sleep(1/FPS)

                

if __name__ == "__main__":
	key = 0x01 # key
	sniper=False
	FPS=999
	speedX=50
	speedY=50
	Toggled=True
	MainExecuted=False

	# Initialisation du GUI

	theme('DarkGrey14') 

	layout = [[Text('Overwatch colour aimbot by Maël Korchef',font=('Montserrat', 14))],
			[Text('Press insert to hide/show GUI',font=('Montserrat', 9))],
          	 [Checkbox('Aimbot On/Off', default=False, enable_events=True, font=('Montserrat', 10))],
			 [Checkbox('Sniper mode (uses rightclick)', default=False, enable_events=True, font=('Montserrat', 10))],
			 [Checkbox('Only while clicking (disable it if triggerbot is enabled)', default=True, enable_events=True, font=('Montserrat', 10))],
			 [Checkbox('Triggerbot (experimental)', default=False, enable_events=True, font=('Montserrat', 10))],
			 [Text("AimAssist speed X :",font=('Montserrat', 12))],
          	 [Slider(range=(10,80), default_value=60, enable_events=True,  size=(40,15), orientation='horizontal')],
			[Text("AimAssist speed Y :",font=('Montserrat', 12))],
          	 [Slider(range=(10,80), default_value=60, enable_events=True,  size=(40,15), orientation='horizontal')],
			[Text("FOV :",font=('Montserrat', 12))],
          	 [Slider(range=(1,256), default_value=128, enable_events=True,  size=(40,15), orientation='horizontal')],
			 [Text("GUI transparency :",font=('Montserrat', 12))],
          	 [Slider(range=(0,50), default_value=20, enable_events=True,  size=(40,15), orientation='horizontal')],
		  [Text("FPS :",font=('Montserrat', 12))],
		  [Spin([i for i in range(1,1000)], initial_value=999, enable_events=True), Text('FPS',font=('Montserrat', 10))],
			[Text("Visuals :",font=('Montserrat', 12))],
			[Checkbox('Show box overlay', default=True, enable_events=True, font=('Montserrat', 10))],
			[Checkbox('Show texts', default=True, enable_events=True, font=('Montserrat', 10))],
			[Checkbox('Show FOV circle', default=True, enable_events=True, font=('Montserrat', 10))],
			[Checkbox('Show Outlines', default=False, enable_events=True, font=('Montserrat', 10))],
			[Checkbox('Show advanced settings', default=False, enable_events=True, font=('Montserrat', 10))],
		  ]
	layout2 = [[Text('Advanced settings :',font=('Montserrat', 14))],
	[Text("Color detection (magenta recommended) :",font=('Montserrat', 12))],
	[Button(button_text="Color picker",enable_events=True,button_color="black")],
	[Text("Color tolerance :",font=('Montserrat', 12))],
    [Slider(range=(1,100), default_value=50, enable_events=True,  size=(40,15), orientation='horizontal')],
	[Text("Screen ID (change this if you use more than one screen) :",font=('Montserrat', 12))],
	[Spin([i for i in range(0,10)], initial_value=0, enable_events=True)],
	[Text("Aim jitter (adds random movements) :",font=('Montserrat', 12))],
    [Slider(range=(0,50), default_value=0, enable_events=True,  size=(40,15), orientation='horizontal')],
	[Text("Aim preference : ",font=('Montserrat', 12))],
	 [Radio('Bodyshots', "RADIO3", default=True,enable_events=True, font=('Montserrat', 10)),
    Radio('Headshots', "RADIO3", default=False, enable_events=True, font=('Montserrat', 10)),
	Radio('Feet', "RADIO3", default=False, enable_events=True, font=('Montserrat', 10))],
	[Text("OBS window name :",font=('Montserrat', 12))],
	[Combo(['Projecteur fenêtré (source) - Capture de jeu'], default_value="Projecteur fenêtré (source) - Capture de Jeu", enable_events=True, font=('Montserrat', 10))],
	]
		  
		  

	window = Window('DivertiAimbot', layout,no_titlebar=True,grab_anywhere=True,keep_on_top=True,alpha_channel=.97)
	window2 = Window('Advanced settings', layout2,no_titlebar=True,grab_anywhere=True,keep_on_top=True,alpha_channel=.97)
	print("Aimbot v1.2 by Maël Korchef")
	Main(key,FPS=FPS)
	

			


	